from pathlib import Path
import pandas as pd

from src.data_validation import validate_data


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# print(DATA_DIR)

def load_data():
    products = pd.read_csv(DATA_DIR / "products.csv")
    inventory = pd.read_csv(DATA_DIR / "inventory.csv")
    sales = pd.read_csv(DATA_DIR / "sales.csv", parse_dates=["date"])
    competitors = pd.read_csv(DATA_DIR / "competitors.csv",parse_dates=["observed_at"])
    pricing = pd.read_csv(DATA_DIR / "pricing.csv")

    return {
        "products": products,
        "inventory": inventory,
        "sales": sales,
        "competitors": competitors,
        "pricing": pricing
    }

if __name__=="__main__":
    data = load_data()

    for name, df in data.items():
        print(f"\n{name.upper()}")
        print("Shape:", df.shape)
        print(df.head(3))

    
    errors, warnings = validate_data(data)
    print("\nVALIDATION RESULTS")
    for warning in warnings:
        print("WARNING:", warning)

    for error in errors:
        print("ERROR:", error)

    if not errors:
        print("\nData validation passed!")
    else:
        print("\nData validation failed!")