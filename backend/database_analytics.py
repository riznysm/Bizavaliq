
import argparse

from getpass import getpass

import psycopg

from backend.account_repository import (
    authenticate_account
)

from backend.repository import (
    get_all_datasets,
    get_products_by_dataset
)

from backend.analytics import analyze_business


def main():

    parser = argparse.ArgumentParser(
        description="Private business analytics."
    )

    parser.add_argument(
        "--dataset",
        type=int,
        help="Dataset ID"
    )

    arguments = parser.parse_args()


    try:

        email = input("Account email: ")

        password = getpass("Password: ")

        user = authenticate_account(
            email,
            password
        )

        if user is None:

            print(
                "Invalid email or password."
            )

            return


        owner_id = user["user_id"]


        if arguments.dataset is None:

            datasets = get_all_datasets(
                owner_id
            )

            print()

            print("Your private datasets")
            print("=" * 40)

            if not datasets:

                print(
                    "No datasets available."
                )

                return


            for dataset in datasets:

                print(
                    f"ID: {dataset[0]} | "
                    f"Name: {dataset[1]} | "
                    f"Created: {dataset[2]}"
                )

            return


        if not (
            1 <= arguments.dataset <= 2147483647
        ):

            print("Invalid dataset ID.")

            return


        products = get_products_by_dataset(

            arguments.dataset,

            owner_id

        )


        if not products:

            print(
                "Dataset not found or empty."
            )

            return


        report = analyze_business(
            products
        )


        print()

        print("Bizavaliq - Financial Report")
        print("=" * 40)


        print(
            "Account:",
            user["full_name"]
        )

        print(
            "Products:",
            report["total_products"]
        )

        print(
            "Total revenue:",
            f'Rs. {report["total_revenue"]:,.2f}'
        )

        print(
            "Total expenses:",
            f'Rs. {report["total_expenses"]:,.2f}'
        )

        print(
            "Total profit:",
            f'Rs. {report["total_profit"]:,.2f}'
        )


        margin = report["profit_margin"]

        print(
            "Profit margin:",
            f"{margin:.2f}%"
            if margin is not None
            else "N/A"
        )


        print(
            "Business status:",
            report["business_status"]
        )


        best_product = report["best_product"]

        if best_product:

            print(
                "Highest revenue product:",
                best_product["name"]
            )


        print(
            "Loss-making products:",
            ", ".join(
                report["loss_products"]
            ) or "None"
        )


    except ValueError as error:

        print(
            "Analytics failed:",
            error
        )


    except psycopg.Error:

        print(
            "Database operation failed."
        )


if __name__ == "__main__":

    main()
