
from data_loader import load_data
from inventory_engine import calculate_inventory_metrics


def main():

    data = load_data()

    inventory_results = calculate_inventory_metrics(
        sales=data["sales"],
        inventory=data["inventory"]
    )

    print("\nINVENTORY RECOMMENDATIONS")
    print(inventory_results.to_string(index=False))

    # Save results for inspection
    inventory_results.to_csv(
        "inventory_recommendations.csv",
        index=False
    )

    print("\nInventory analysis completed!")


if __name__ == "__main__":
    main()
