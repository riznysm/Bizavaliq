
import unittest

from backend.security import (
    MIN_PASSWORD_LENGTH,
    MAX_PASSWORD_LENGTH,
    validate_password,
    hash_password,
    verify_password,
    password_needs_rehash
)


class PasswordSecurityTests(unittest.TestCase):

    def setUp(self):

        self.password = "Example test passphrase 123!"


    def test_password_policy(self):

        self.assertEqual(
            MIN_PASSWORD_LENGTH,
            8
        )

        self.assertEqual(
            MAX_PASSWORD_LENGTH,
            128
        )


    def test_valid_password(self):

        validate_password(
            self.password
        )


    def test_minimum_password_length(self):

        password = "Test123!"

        validate_password(password)

        stored_hash = hash_password(password)

        self.assertTrue(
            verify_password(
                password,
                stored_hash
            )
        )


    def test_short_password(self):

        with self.assertRaises(ValueError):

            validate_password(
                "1234567"
            )


    def test_maximum_password_length(self):

        validate_password(
            "x" * 128
        )


    def test_long_password(self):

        with self.assertRaises(ValueError):

            validate_password(
                "x" * 129
            )


    def test_password_is_hashed(self):

        result = hash_password(
            self.password
        )

        self.assertNotEqual(
            result,
            self.password
        )

        self.assertTrue(
            result.startswith("$argon2id$")
        )


    def test_correct_password(self):

        stored_hash = hash_password(
            self.password
        )

        self.assertTrue(
            verify_password(
                self.password,
                stored_hash
            )
        )


    def test_incorrect_password(self):

        stored_hash = hash_password(
            self.password
        )

        self.assertFalse(
            verify_password(
                "Incorrect test password!",
                stored_hash
            )
        )


    def test_random_salt(self):

        first_hash = hash_password(
            self.password
        )

        second_hash = hash_password(
            self.password
        )

        self.assertNotEqual(
            first_hash,
            second_hash
        )


    def test_invalid_hash(self):

        self.assertFalse(
            verify_password(
                self.password,
                "invalid-hash"
            )
        )


    def test_current_hash_parameters(self):

        stored_hash = hash_password(
            self.password
        )

        self.assertFalse(
            password_needs_rehash(
                stored_hash
            )
        )


if __name__ == "__main__":

    unittest.main()
