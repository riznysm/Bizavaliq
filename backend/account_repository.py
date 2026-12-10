
from email_validator import (
    validate_email,
    EmailNotValidError
)

from backend.database import get_connection
from backend.config import DEMO_MODE, DEMO_ACCOUNT_LIMIT, DemoCapacityError

from backend.security import (
    hash_password,
    verify_password
)


def normalize_email(email):

    email = email.strip()

    try:

        result = validate_email(
            email,
            check_deliverability=False
        )

    except EmailNotValidError as error:

        raise ValueError(
            "Enter a valid email address."
        ) from error

    normalized = result.normalized.lower()

    if len(normalized) > 254:

        raise ValueError(
            "Email address is too long."
        )

    return normalized


def validate_full_name(full_name):

    full_name = full_name.strip()

    if not full_name:

        raise ValueError(
            "Full name is required."
        )

    if len(full_name) > 100:

        raise ValueError(
            "Full name must not exceed "
            "100 characters."
        )

    if any(
        not character.isprintable()
        for character in full_name
    ):

        raise ValueError(
            "Full name contains invalid characters."
        )

    return full_name


def create_account(
    full_name,
    email,
    password
):

    full_name = validate_full_name(
        full_name
    )

    email = normalize_email(email)

    password_hash = hash_password(
        password
    )

    with get_connection() as connection:

        with connection.cursor() as cursor:

            if DEMO_MODE:
                # Serialize the quota check and insert across public demo requests.
                cursor.execute("SELECT pg_advisory_xact_lock(813331002)")
                cursor.execute("SELECT count(*) FROM public.app_users")
                if cursor.fetchone()[0] >= DEMO_ACCOUNT_LIMIT:
                    raise DemoCapacityError("The public demo has reached its account limit.")

            cursor.execute(
                """
                INSERT INTO public.app_users (
                    full_name,
                    email,
                    password_hash
                )

                VALUES (%s, %s, %s)

                ON CONFLICT (email)
                DO NOTHING

                RETURNING
                    user_id,
                    full_name,
                    email,
                    created_at;
                """,
                (
                    full_name,
                    email,
                    password_hash
                )
            )

            result = cursor.fetchone()

            if result is None:

                raise ValueError(
                    "An account with this email "
                    "already exists."
                )

    return {
        "user_id": result[0],
        "full_name": result[1],
        "email": result[2],
        "created_at": result[3]
    }


def authenticate_account(
    email,
    password
):

    try:

        email = normalize_email(email)

    except ValueError:

        return None

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    user_id,
                    full_name,
                    email,
                    password_hash,
                    created_at

                FROM public.app_users

                WHERE email = %s;
                """,
                (email,)
            )

            result = cursor.fetchone()

    if result is None:

        return None

    stored_hash = result[3]

    if not verify_password(
        password,
        stored_hash
    ):

        return None

    return {
        "user_id": result[0],
        "full_name": result[1],
        "email": result[2],
        "created_at": result[4]
    }
