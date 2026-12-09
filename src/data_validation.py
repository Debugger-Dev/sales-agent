
def validate_data(data):

    errors = []
    warnings = []

    # 1. Required columns
    required_columns = {
        "products": ["sku", "product_name", "category", "brand"],
        "inventory": ["sku", "current_stock", "lead_time_days"],
        "sales": ["sku", "date", "units_sold"],
        "competitors": [
            "sku", "competitor_name", "competitor_price",
            "competitor_stock", "observed_at"
        ],
        "pricing": ["sku", "cost_price", "selling_price"]
    }

    for table, columns in required_columns.items():
        missing = set(columns) - set(data[table].columns)

        if missing:
            errors.append(
                f"{table}: missing columns {sorted(missing)}"
            )

    # Stop further checks if the schema is incomplete
    if errors:
        return errors, warnings

    products = data["products"]
    inventory = data["inventory"]
    sales = data["sales"]
    competitors = data["competitors"]
    pricing = data["pricing"]

    # 2. Check product master
    if products["sku"].isna().any():
        errors.append("Products: missing SKU values")

    if products["sku"].duplicated().any():
        errors.append("Products: duplicate SKUs found")

    valid_skus = set(products["sku"].dropna())

    # 3. Check SKU references and uniqueness
    for table_name in ["inventory", "sales", "competitors", "pricing"]:
        df = data[table_name]

        if df["sku"].isna().any():
            errors.append(f"{table_name}: missing SKU values")

        unknown_skus = set(df["sku"].dropna()) - valid_skus

        if unknown_skus:
            errors.append(
                f"{table_name}: unknown SKUs {sorted(unknown_skus)}"
            )

    for table_name in ["inventory", "competitors", "pricing"]:
        if data[table_name]["sku"].duplicated().any():
            errors.append(f"{table_name}: duplicate SKU records")

    # 4. Inventory validation
    if (inventory["current_stock"] < 0).any():
        errors.append("Inventory: negative stock found")

    if (inventory["lead_time_days"] <= 0).any():
        errors.append("Inventory: lead time must be positive")

    # 5. Sales validation
    if (sales["units_sold"] < 0).any():
        errors.append("Sales: negative units_sold found")

    if sales.duplicated(["sku", "date"]).any():
        errors.append("Sales: duplicate SKU/date records")

    # Check expected 30-day sales history
    sales_counts = sales.groupby("sku")["date"].nunique()

    incomplete = sales_counts[sales_counts != 30]

    if not incomplete.empty:
        warnings.append(
            f"Sales: expected 30 dates per SKU; "
            f"{len(incomplete)} SKUs have incomplete history"
        )

    # 6. Competitor validation
    valid_statuses = {"IN_STOCK", "OUT_OF_STOCK", "UNKNOWN"}

    invalid_status = ~competitors["competitor_stock"].isin(
        valid_statuses
    )

    if invalid_status.any():
        errors.append("Competitors: invalid stock status")

    invalid_competitor_price = (
        competitors["competitor_price"].notna()
        & (competitors["competitor_price"] <= 0)
    )

    if invalid_competitor_price.any():
        errors.append("Competitors: non-positive competitor price")

    # 7. Pricing validation
    if (pricing["cost_price"] <= 0).any():
        errors.append("Pricing: cost price must be positive")

    if (pricing["selling_price"] <= 0).any():
        errors.append("Pricing: selling price must be positive")

    return errors, warnings
