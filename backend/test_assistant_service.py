import os
import unittest

from unittest.mock import patch

import httpx

from backend.local_knowledge import (
    local_answer,
)

from backend.assistant_service import (
    answer_question,
    MODEL_COOLDOWNS,
)


class AssistantServiceTests(unittest.TestCase):

    def setUp(self):
        MODEL_COOLDOWNS.clear()

        self.addCleanup(
            MODEL_COOLDOWNS.clear
        )

        environment = patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "test-key",
                "GEMINI_MODEL": "test-primary",
                "GEMINI_FALLBACK_MODEL": "test-fallback",
                "BIZAVALIQ_CLOUD_AI": "true",
                "BIZAVALIQ_VECTOR_ENABLED": "false",
            },
        )

        environment.start()

        self.addCleanup(
            environment.stop
        )


    def test_01_local_knowledge(self):
        result = local_answer(
            "How can I improve business profit?"
        )

        self.assertEqual(
            result["mode"],
            "local",
        )

        self.assertTrue(
            result["references"]
        )

        self.assertIn(
            "profit",
            result["answer"].lower(),
        )


    def test_02_unknown_question(self):
        result = local_answer(
            "zzzxxy qqqzzz"
        )

        self.assertEqual(
            result["references"],
            [],
        )

        self.assertIn(
            "does not contain",
            result["answer"],
        )


    @patch("backend.assistant_service.get_vector_references")
    @patch("backend.assistant_service.generate_with_retry")
    def test_03_local_mode_never_calls_cloud(
        self,
        generate,
        vector,
    ):
        result = answer_question(
            "What is profit?",
            mode="local",
        )

        self.assertEqual(
            result["mode"],
            "local",
        )

        generate.assert_not_called()
        vector.assert_not_called()


    @patch("backend.assistant_service.generate_with_retry")
    def test_04_cloud_disabled(self, generate):
        with patch.dict(
            os.environ,
            {"BIZAVALIQ_CLOUD_AI": "false"},
        ):
            result = answer_question(
                "What is profit?",
                mode="cloud",
            )

        self.assertEqual(
            result["mode"],
            "local",
        )

        generate.assert_not_called()


    @patch("backend.assistant_service.generate_with_retry")
    def test_05_cloud_success(self, generate):
        generate.return_value = (
            "Profit is revenue minus expenses.",
            "test-primary",
        )

        result = answer_question(
            "What is profit?",
            mode="cloud",
        )

        self.assertEqual(
            result["mode"],
            "cloud",
        )

        self.assertEqual(
            result["model"],
            "test-primary",
        )


    @patch("backend.assistant_service.generate_with_retry")
    @patch("backend.assistant_service.get_vector_references")
    def test_06_neon_unavailable(
        self,
        vector,
        generate,
    ):
        vector.side_effect = ConnectionError(
            "Simulated database failure"
        )

        generate.return_value = (
            "Profit is revenue minus expenses.",
            "test-primary",
        )

        with patch.dict(
            os.environ,
            {"BIZAVALIQ_VECTOR_ENABLED": "true"},
        ):
            result = answer_question(
                "What is profit?",
                mode="cloud",
            )

        self.assertEqual(
            result["mode"],
            "cloud",
        )

        self.assertEqual(
            result["retrieval"],
            "local",
        )


    @patch("backend.assistant_service.sleep")
    @patch("backend.assistant_service.httpx.Client")
    def test_07_all_models_unavailable(
        self,
        client,
        delay,
    ):
        post = (
            client.return_value
            .__enter__.return_value.post
        )

        post.return_value = httpx.Response(
            503
        )

        result = answer_question(
            "What is profit?",
            mode="cloud",
        )

        self.assertEqual(
            result["mode"],
            "local",
        )

        self.assertTrue(
            result["references"]
        )

        self.assertEqual(
            post.call_count,
            4,
        )


    @patch("backend.assistant_service.sleep")
    @patch("backend.assistant_service.httpx.Client")
    def test_08_alternate_model(
        self,
        client,
        delay,
    ):
        post = (
            client.return_value
            .__enter__.return_value.post
        )

        post.side_effect = [
            httpx.Response(503),
            httpx.Response(503),
            httpx.Response(
                200,
                json={
                    "candidates": [{
                        "finishReason": "STOP",
                        "content": {
                            "parts": [{
                                "text": (
                                    "Profit equals "
                                    "revenue minus expenses."
                                )
                            }]
                        }
                    }]
                },
            ),
        ]

        result = answer_question(
            "What is profit?",
            mode="cloud",
        )

        self.assertEqual(
            result["mode"],
            "cloud",
        )

        self.assertEqual(
            result["model"],
            "test-fallback",
        )


    @patch("backend.assistant_service.httpx.Client")
    def test_09_quota_failure(self, client):
        post = (
            client.return_value
            .__enter__.return_value.post
        )

        post.return_value = httpx.Response(
            429
        )

        result = answer_question(
            "What is profit?",
            mode="cloud",
        )

        self.assertEqual(
            result["mode"],
            "local",
        )

        self.assertEqual(
            post.call_count,
            1,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)