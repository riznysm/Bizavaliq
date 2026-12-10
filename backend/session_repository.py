
import hashlib
import secrets
import re

from backend.database import get_connection


SESSION_DURATION_SECONDS = 8 * 60 * 60


def generate_session_token():

    return secrets.token_urlsafe(32)


def valid_token_format(token):

    if not isinstance(token, str):
        return False

    return re.fullmatch(
        r"[A-Za-z0-9_-]{43}",
        token
    ) is not None


def hash_session_token(token):

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def create_session(user_id, previous_token=None):

    token = generate_session_token()

    token_hash = hash_session_token(token)

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                DELETE FROM public.user_sessions

                WHERE expires_at <= CURRENT_TIMESTAMP;
                """
            )

            if valid_token_format(previous_token):

                cursor.execute(
                    """
                    DELETE FROM public.user_sessions

                    WHERE token_hash = %s;
                    """,
                    (
                        hash_session_token(previous_token),
                    )
                )

            cursor.execute(
                """
                INSERT INTO public.user_sessions (
                    user_id,
                    token_hash,
                    expires_at
                )

                VALUES (
                    %s,
                    %s,
                    CURRENT_TIMESTAMP
                    + (%s * INTERVAL '1 second')
                );
                """,
                (
                    user_id,
                    token_hash,
                    SESSION_DURATION_SECONDS
                )
            )

    return token


def get_session_user(token):

    if not valid_token_format(token):

        return None

    token_hash = hash_session_token(token)

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    u.user_id,
                    u.full_name,
                    u.email,
                    u.created_at

                FROM public.user_sessions AS s

                INNER JOIN public.app_users AS u

                    ON s.user_id = u.user_id

                WHERE s.token_hash = %s

                  AND s.expires_at > CURRENT_TIMESTAMP;
                """,
                (token_hash,)
            )

            result = cursor.fetchone()

    if result is None:

        return None

    return {
        "user_id": result[0],
        "full_name": result[1],
        "email": result[2],
        "created_at": result[3]
    }


def revoke_session(token):

    if not valid_token_format(token):

        return

    token_hash = hash_session_token(token)

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                DELETE FROM public.user_sessions

                WHERE token_hash = %s;
                """,
                (token_hash,)
            )
