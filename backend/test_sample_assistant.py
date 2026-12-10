import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.auth_api import get_current_user
from backend.rag_api import app


ORIGIN = "http://127.0.0.1:5173"


class SampleAssistantTests(unittest.TestCase):

    def setUp(self):

        previous = app.dependency_overrides.copy()

        self.addCleanup(
            self.restore_overrides,
            previous,
        )

        app.dependency_overrides[get_current_user] = (
            lambda: {"user_id": 1}
        )

        self.client = TestClient(app)

        self.addCleanup(self.client.close)

    @staticmethod
    def restore_overrides(previous):

        app.dependency_overrides.clear()

        app.dependency_overrides.update(previous)

    def ask(self, question_id, origin=ORIGIN):

        return self.client.post(
            "/api/assistant/ask",

            headers={
                "Origin": origin
            },

            json={
                "question_id": question_id
            },
        )

    @patch(
        "backend.ml_api.ask_gemini",
        side_effect=AssertionError(
            "Unexpected cloud call"
        ),
    )
    def test_all_sample_answers_without_key(
        self,
        cloud,
    ):

        cases = {
            "summary": [
                "LKR 850,000",
                "LKR 620,000",
                "LKR 230,000",
                "27.06%",
            ],

            "profit": [
                "Laptop",
                "LKR 150,000",
            ],

            "loss": [
                "Accessories",
                "LKR 10,000",
            ],

            "improve": [
                "Accessories",
                "Laptop",
            ],
        }

        with patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "",
                "BIZAVALIQ_CLOUD_AI": "false",
            },
        ):

            for question_id, expected in cases.items():

                with self.subTest(
                    question_id=question_id
                ):

                    response = self.ask(question_id)

                    self.assertEqual(
                        response.status_code,
                        200,
                        response.text,
                    )

                    data = response.json()

                    self.assertEqual(
                        data["mode"],
                        "local",
                    )

                    self.assertEqual(
                        data["model"],
                        "local-rules",
                    )

                    for value in expected:

                        self.assertIn(
                            value,
                            data["answer"],
                        )

        cloud.assert_not_called()

    @patch(
        "backend.ml_api.ask_gemini",
        side_effect=AssertionError(
            "Unexpected cloud call"
        ),
    )
    def test_sample_stays_local_when_cloud_enabled(
        self,
        cloud,
    ):

        with patch.dict(
            os.environ,
            {"BIZAVALIQ_CLOUD_AI": "true"},
        ):

            response = self.ask("summary")

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertEqual(
            response.json()["mode"],
            "local",
        )

        cloud.assert_not_called()

    def test_invalid_question(self):

        self.assertEqual(
            self.ask("invalid").status_code,
            422,
        )

    def test_untrusted_origin(self):

        self.assertEqual(
            self.ask(
                "summary",
                "https://untrusted.example",
            ).status_code,
            403,
        )

    def test_authentication_required(self):

        app.dependency_overrides.pop(
            get_current_user
        )

        self.assertEqual(
            self.ask("summary").status_code,
            401,
        )

    @patch(
        "backend.assistant_service.generate_with_retry"
    )
    @patch(
        "backend.assistant_service.get_vector_references"
    )
    def test_local_knowledge_without_cloud_consent(
        self,
        vector,
        generate,
    ):

        response = self.client.post(
            "/api/knowledge/ask",

            headers={
                "Origin": ORIGIN
            },

            json={
                "question": "What is profit?",
                "mode": "local",
                "consent": False,
            },
        )

        self.assertEqual(
            response.status_code,
            200,
            response.text,
        )

        self.assertEqual(
            response.json()["mode"],
            "local",
        )

        self.assertTrue(
            response.json()["references"]
        )

        vector.assert_not_called()

        generate.assert_not_called()

    def test_cloud_consent_required(self):

        response = self.client.post(
            "/api/knowledge/ask",

            headers={
                "Origin": ORIGIN
            },

            json={
                "question": "What is profit?",
                "mode": "cloud",
                "consent": False,
            },
        )

        self.assertEqual(
            response.status_code,
            400,
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)