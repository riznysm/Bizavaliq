
import argparse

from getpass import getpass
from decimal import DecimalException

import psycopg

from backend.account_repository import (
    authenticate_account
)

from backend.data_loader import load_products

from backend.repository import save_dataset


def main():

    parser = argparse.ArgumentParser(
        description="Import a private business dataset."
    )

    parser.add_argument(
        "file",
        help="CSV or XLSX file path"
    )

    parser.add_argument(
        "--name",
        required=True,
        help="Dataset name"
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


        products = load_products(
            arguments.file
        )


        dataset_id = save_dataset(

            arguments.name,

            products,

            owner_user_id=user["user_id"]

        )


        print()

        print(
            "Dataset imported successfully!"
        )

        print(
            "Dataset ID:",
            dataset_id
        )

        print(
            "Dataset name:",
            arguments.name
        )

        print(
            "Owner:",
            user["full_name"]
        )

        print(
            "Products imported:",
            len(products)
        )


    except (
        OSError,
        ValueError,
        DecimalException
    ) as error:

        print(
            "Import failed:",
            error
        )


    except psycopg.Error:

        print(
            "Database operation failed."
        )


if __name__ == "__main__":

    main()
