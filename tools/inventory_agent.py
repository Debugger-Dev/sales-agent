"""
This agent analyzes the demand using forecase demand tool and
calculated the re-order point,re-order quantity

"""
import sys
from pathlib import Path
from typing import TypedDict, Annotated

from langchain_core.messages import BaseMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from llm_client import llm
from inventory_tools import create_inventory_tools


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.dataloader import load_data

# load data and create tools
data = load_data()
tools = create_inventory_tools(data)

# Tool binding
llm_with_tools = llm.bind_tools(tools)


#  graph state
class InventoryState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


#  agent node
SYSTEM_PROMPT = """
You are a Retail Inventory Analyst.

Analyze the requested SKU using the available tools.

Rules:
- Always retrieve stock and sales information using tools.
- Use Python tools for all inventory calculations.
- Never invent business data.
- Never modify stock or place purchase orders.
- Flag zero demand or incomplete data for review.
- Do not make pricing decisions.

Provide:
- Current stock
- Average daily demand
- Reorder point
- Recommended reorder quantity
- Inventory risk
- Explanation
"""


def inventory_agent(state: InventoryState):

    messages = state["messages"]

    response = llm_with_tools.invoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages
        ]
    )

    return {"messages": [response]}


#  graph build
builder = StateGraph(InventoryState)

builder.add_node("agent", inventory_agent)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "agent")

builder.add_conditional_edges(
    "agent",
    tools_condition,
    {
        "tools": "tools",
        END: END
    }
)

builder.add_edge("tools", "agent")

#graph compile
inventory_graph = builder.compile()


#agent run
if __name__ == "__main__":

    sku = str(data["products"].iloc[0]["sku"])

    result = inventory_graph.invoke({
        "messages": [
            {
                "role": "user",
                "content": f"Analyze inventory for SKU {sku}."
            }
        ]
    })

    print("\nINVENTORY AGENT RESULT:")
    print(result["messages"][-1].content)
