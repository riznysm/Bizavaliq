import argparse
from backend.data_loader import load_products
from backend.analytics import analyze_business


def main():

    parser = argparse.ArgumentParser(
        description="Bizavaliq Business Analytics"
    )

    parser.add_argument(
        "file",
        nargs="?",
        help="Path to a CSV or Excel file"
    )

    args = parser.parse_args()

    try:
        products = load_products(args.file)

    except (OSError, ValueError) as error:
        print(f"Unable to load business data: {error}")
        return

    report = analyze_business(products)

    print("Bizavaliq - Business Intelligence")
    print("=" * 45)

    for product in report["products"]:
        print(f"\nProduct: {product['name']}")
        print(f"Revenue: Rs. {product['revenue']:,.2f}")
        print(f"Expenses: Rs. {product['expenses']:,.2f}")
        print(f"Profit/Loss: Rs. {product['profit']:,.2f}")
        print(f"Status: {product['status']}")

    print("\n" + "=" * 45)
    print("BUSINESS SUMMARY")
    print("=" * 45)

    print(f"Total Products: {report['total_products']}")
    print(f"Total Revenue: Rs. {report['total_revenue']:,.2f}")
    print(f"Total Expenses: Rs. {report['total_expenses']:,.2f}")
    print(f"Total Profit/Loss: Rs. {report['total_profit']:,.2f}")

    margin = report["profit_margin"]

    if margin is not None:
        print(f"Profit Margin: {margin:.2f}%")
    else:
        print("Profit Margin: N/A")

    best_product = report["best_product"]

    if best_product is not None:
        print(f"Top Product by Revenue: {best_product['name']}")

    print(f"Business Status: {report['business_status']}")

    print("\nBUSINESS ALERTS")
    print("-" * 45)

    if report["loss_products"]:
        for name in report["loss_products"]:
            print(f"WARNING: {name} is losing money.")
    else:
        print("No loss-making products detected.")


if __name__ == "__main__":
    main()
