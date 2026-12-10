from threading import BoundedSemaphore

from argon2 import PasswordHasher
from argon2.low_level import Type

from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError
)


MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


# Keep concurrent Argon2 allocations bounded on small hosting instances.
_hash_slots = BoundedSemaphore(2)
password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID
)


def validate_password(password):

    if len(password) < MIN_PASSWORD_LENGTH:

        raise ValueError(
            "Password must contain at least "
            f"{MIN_PASSWORD_LENGTH} characters."
        )

    if len(password) > MAX_PASSWORD_LENGTH:

        raise ValueError(
            "Password must not exceed "
            f"{MAX_PASSWORD_LENGTH} characters."
        )


def hash_password(password):

    validate_password(password)

    with _hash_slots:
        return password_hasher.hash(password)


def verify_password(password, stored_hash):

    if not (
        MIN_PASSWORD_LENGTH
        <= len(password)
        <= MAX_PASSWORD_LENGTH
    ):

        return False

    try:

        with _hash_slots:
            return password_hasher.verify(stored_hash, password)

    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError
    ):

        return False


def password_needs_rehash(stored_hash):

    return password_hasher.check_needs_rehash(
        stored_hash
    )