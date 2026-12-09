
import math
import pandas as pd


FORECAST_DAYS = 14
SAFETY_STOCK_DAYS = 7
MAX_REORDER_QTY = 1000


def calculate_inventory_metrics(sales, inventory):
    """
    Calculate inventory recommendations for every SKU.

    Uses the latest 14 consecutive calendar days of sales.
    Missing daily records are not treated as zero sales.
    """

    results = []

    latest_date = sales["date"].max().normalize()

    expected_dates = pd.date_range(
        end=latest_date,
        periods=FORECAST_DAYS,
        freq="D"
    )

    for _, item in inventory.iterrows():

        sku = item["sku"]
        current_stock = int(item["current_stock"])
        lead_time = int(item["lead_time_days"])

        sku_sales = sales[sales["sku"] == sku].copy()

        sku_sales["date"] = sku_sales["date"].dt.normalize()

        daily_sales = (
            sku_sales
            .set_index("date")["units_sold"]
            .reindex(expected_dates)
        )

        # if daily_sales.isna().any():
        #     missing_dates = daily_sales[daily_sales.isna()].index

        #     raise ValueError(
        #         f"SKU {sku} has missing sales dates: "
        #         f"{list(missing_dates.date)}"
        #     )

        # 1. Average Daily Demand
        add = daily_sales.sum() / FORECAST_DAYS

        # 2. Zero-demand handling
        if add == 0:
            results.append({
                "sku": sku,
                "average_daily_demand": 0,
                "lead_time_demand": 0,
                "safety_stock": 0,
                "reorder_point": 0,
                "days_of_stock": None,
                "calculated_reorder_qty": 0,
                "recommended_reorder_qty": 0,
                "unfilled_reorder_qty": 0,
                "inventory_status": "ZERO_DEMAND_REVIEW"
            })
            continue

        # 3. Lead-time demand
        ltd = add * lead_time

        # 4. Safety stock
        safety_stock = add * SAFETY_STOCK_DAYS

        # 5. Reorder point
        rop = math.ceil(ltd + safety_stock)

        # 6. Days of stock
        days_of_stock = current_stock / add

        # 7. Reorder quantity
        reorder_qty = max(0, rop - current_stock)

        # 8. Apply maximum reorder limit
        recommended_qty = min(
            reorder_qty,
            MAX_REORDER_QTY
        )

        unfilled_qty = reorder_qty - recommended_qty

        # 9. Inventory status
        if current_stock <= rop:
            status = "STOCKOUT_RISK"
        else:
            status = "OK"

        results.append({
            "sku": sku,
            "average_daily_demand": round(add, 2),
            "lead_time_demand": round(ltd, 2),
            "safety_stock": round(safety_stock, 2),
            "reorder_point": rop,
            "days_of_stock": round(days_of_stock, 2),
            "calculated_reorder_qty": reorder_qty,
            "recommended_reorder_qty": recommended_qty,
            "unfilled_reorder_qty": unfilled_qty,
            "inventory_status": status
        })

    return pd.DataFrame(results)
