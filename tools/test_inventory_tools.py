

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.dataloader import load_data
from tools.inventory_tools import create_inventory_tools

data = load_data()

tools = create_inventory_tools(data)

# Create a dictionary for convenient testing
tool_map = {
    tool.name: tool
    for tool in tools
}

sku = data["products"].iloc[0]["sku"]

print("Testing SKU:", sku)

print("\n1. STOCK")
print(tool_map["get_stock"].invoke({"sku": sku}))

print("\n2. SALES HISTORY")
print(tool_map["get_sales_history"].invoke({"sku": sku}))

print("\n3. DEMAND FORECAST")
print(tool_map["forecast_demand"].invoke({"sku": sku}))

print("\n4. REORDER POINT")
print(tool_map["calculate_reorder_point"].invoke({"sku": sku}))

print("\n5. REORDER QUANTITY")
print(tool_map["calculate_reorder_quantity"].invoke({"sku": sku}))
