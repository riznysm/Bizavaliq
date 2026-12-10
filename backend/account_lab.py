
import argparse

from getpass import getpass

import psycopg

from backend.account_repository import (
    create_account,
    authenticate_account
)


def register():

    print()
    print("Bizavaliq - Account Registration")
    print("=" * 40)

    full_name = input("Full name: ")

    email = input("Email address: ")

    password = getpass("Password: ")

    confirmation = getpass(
        "Confirm password: "
    )

    if password != confirmation:

        print(
            "Registration failed: "
            "Passwords do not match."
        )

        return

    try:

        account = create_account(
            full_name,
            email,
            password
        )

        print()
        print("Account created successfully!")

        print(
            "User ID:",
            account["user_id"]
        )

        print(
            "Full name:",
            account["full_name"]
        )

        print(
            "Email:",
            account["email"]
        )

    except ValueError as error:

        print(
            "Registration failed:",
            error
        )

    except psycopg.Error:

        print(
            "Database error. "
            "Check the database connection."
        )


def login():

    print()
    print("Bizavaliq - Account Verification")
    print("=" * 40)

    email = input("Email address: ")

    password = getpass("Password: ")

    try:

        account = authenticate_account(
            email,
            password
        )

        if account is None:

            print(
                "Login failed: "
                "Invalid email or password."
            )

            return

        print()
        print("Credentials verified successfully!")

        print(
            "Welcome,",
            account["full_name"]
        )

        print(
            "User ID:",
            account["user_id"]
        )

    except psycopg.Error:

        print(
            "Database error. "
            "Check the database connection."
        )


def main():

    parser = argparse.ArgumentParser(
        description="Bizavaliq account practice"
    )

    parser.add_argument(
        "action",
        choices=["register", "login"]
    )

    arguments = parser.parse_args()

    if arguments.action == "register":

        register()

    elif arguments.action == "login":

        login()


if __name__ == "__main__":

    main()
