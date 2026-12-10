
import psycopg

from backend.database import get_connection


def main():

    try:
        with get_connection() as connection:

            with connection.cursor() as cursor:

                cursor.execute(
                    "SELECT current_database(), current_user;"
                )

                result = cursor.fetchone()

                print("Database connection successful!")
                print("Database:", result[0])
                print("Connected user:", result[1])

    except (psycopg.Error, ValueError) as error:
        print("Database connection failed.")
        print(error)


if __name__ == "__main__":
    main()
