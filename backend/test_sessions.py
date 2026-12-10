
import unittest

from backend.session_repository import (
    SESSION_DURATION_SECONDS,
    generate_session_token,
    valid_token_format,
    hash_session_token
)


class SessionSecurityTests(unittest.TestCase):

    def test_session_duration(self):

        self.assertEqual(
            SESSION_DURATION_SECONDS,
            28800
        )


    def test_token_length(self):

        token = generate_session_token()

        self.assertEqual(
            len(token),
            43
        )


    def test_token_format(self):

        token = generate_session_token()

        self.assertTrue(
            valid_token_format(token)
        )


    def test_tokens_are_different(self):

        tokens = {
            generate_session_token()
            for _ in range(100)
        }

        self.assertEqual(
            len(tokens),
            100
        )


    def test_missing_token(self):

        self.assertFalse(
            valid_token_format(None)
        )


    def test_invalid_token(self):

        self.assertFalse(
            valid_token_format("invalid-token")
        )


    def test_invalid_token_characters(self):

        self.assertFalse(
            valid_token_format("!" * 43)
        )


    def test_hash_length(self):

        token = generate_session_token()

        result = hash_session_token(token)

        self.assertEqual(
            len(result),
            64
        )


    def test_hash_is_deterministic(self):

        token = generate_session_token()

        self.assertEqual(
            hash_session_token(token),
            hash_session_token(token)
        )


    def test_hash_is_not_original_token(self):

        token = generate_session_token()

        self.assertNotEqual(
            token,
            hash_session_token(token)
        )


    def test_different_tokens_different_hashes(self):

        first = generate_session_token()

        second = generate_session_token()

        self.assertNotEqual(
            hash_session_token(first),
            hash_session_token(second)
        )


if __name__ == "__main__":

    unittest.main()
