import math
import pandas as pd


from langchain_core.tools import tool

def create_inventory_tools(data):
    inventory_df = data['inventory']
    sales_df = data['sales']

    def get_product_stock(sku):
        row = inventory_df[inventory_df['sku']==sku]

        if row.empty:
            raise ValueError(f"Unknown SKU: {sku}")

        return row.iloc[0]

    @tool
    def get_stock(sku:str)->dict:
        """Retrieve current stock and supplier lead time for a SKU."""

        row= get_product_stock(sku)

        return {
                    'sku':sku,
                    'current_stock':int(row['current_stock']),
                    "lead_time_days": int(row["lead_time_days"])
                }

    @tool
    def get_sales_history(sku:str)->list:
        """Retrieve the latest 14 daily sales records for a SKU."""
        latest_date = sales_df['date'].max().normalize()
        start_date = (latest_date-pd.Timedelta(days=13))
        records = sales_df[(sales_df['sku']==sku)&(sales_df['date']>=start_date)&(sales_df['date']<latest_date+pd.Timedelta(1))].copy()

        records["date"] = records["date"].dt.strftime("%Y-%m-%d")

        return records[['date','units_sold']].to_dict(orient='records')
    
    @tool
    def forecast_demand(sku:str)->dict:
        """Calculate average daily demand using the latest 14 consecutive calendar days."""
        records = get_sales_history.invoke({'sku':sku})
        print(records)
        # if len(records) != 14:
        #     raise ValueError(
        #         f"SKU {sku} does not have 14 sales records"
        #     )

        dates = [record['date'] for record in records]
        # if len(set(dates)) != 14:
        #     raise ValueError(
        #         f"SKU {sku} has duplicate sales dates"
        #     )

        expected_dates = pd.date_range(end =max(pd.to_datetime(dates)) ,periods=14,freq='D')
        # if set(pd.to_datetime(dates)) != set(expected_dates):
        #     raise ValueError(
        #         f"SKU {sku} has missing sales dates"
        #     )
        total_units = sum(
            0
            if record["units_sold"] is None
            or (isinstance(record["units_sold"], float) and math.isnan(record["units_sold"]))
            else int(record["units_sold"])
            for record in records
        )

        average_daily_demand = total_units / 14
        print({
                "sku": sku,
                "total_units_sold": total_units,
                "average_daily_demand": round(
                    average_daily_demand, 2
                ),
                "forecast_days": 14
            })
        return {
            "sku": sku,
            "total_units_sold": total_units,
            "average_daily_demand": round(
                average_daily_demand, 2
            ),
            "forecast_days": 14
        }

    @tool
    def calculate_reorder_point(sku: str) -> dict:
        """Calculate reorder point using lead-time demand plus seven days of safety stock."""

        stock = get_stock.invoke({"sku": sku})
        forecast = forecast_demand.invoke({"sku": sku})

        add = forecast["average_daily_demand"]
        lead_time = stock["lead_time_days"]
        print(add,lead_time)

        ltd = add * lead_time
        safety_stock = add * 7

        rop = math.ceil(ltd + safety_stock)

        return {
            "sku": sku,
            "lead_time_demand": round(ltd, 2),
            "safety_stock": round(safety_stock, 2),
            "reorder_point": rop
        }


    @tool
    def calculate_reorder_quantity(sku: str) -> dict:
        """Calculate reorder quantity, capped at 1000 units."""

        stock = get_stock.invoke({"sku": sku})
        reorder = calculate_reorder_point.invoke(
            {"sku": sku}
        )

        current_stock = stock["current_stock"]
        rop = reorder["reorder_point"]

        calculated_qty = max(0, rop - current_stock)
        recommended_qty = min(calculated_qty, 1000)

        return {
            "sku": sku,
            "calculated_quantity": calculated_qty,
            "recommended_quantity": recommended_qty,
            "unfilled_quantity": (
                calculated_qty - recommended_qty
            )
        }
    return [
            get_stock,
            get_sales_history,
            forecast_demand,
            calculate_reorder_point,
            calculate_reorder_quantity
        ]
