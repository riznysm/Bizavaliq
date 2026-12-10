import math
import unittest

from unittest.mock import patch

from backend.rag import (
    DIMENSIONS,
    RagError,
    create_embedding,
    ask_knowledge,
    generate_answer,
)


class RagTests(unittest.TestCase):

    @patch("backend.rag.gemini_request")
    def test_embedding_dimensions(self, mock_api):

        mock_api.return_value = {
            "embedding": {
                "values": [1.0] * DIMENSIONS
            }
        }

        result = create_embedding(
            "Business profit",
            "RETRIEVAL_QUERY",
        )

        self.assertEqual(
            len(result),
            DIMENSIONS,
        )

        norm = math.sqrt(
            sum(value ** 2 for value in result)
        )

        self.assertAlmostEqual(
            norm,
            1.0,
        )

    @patch("backend.rag.gemini_request")
    def test_invalid_embedding(self, mock_api):

        mock_api.return_value = {
            "embedding": {
                "values": [1.0, 2.0]
            }
        }

        with self.assertRaises(RagError):

            create_embedding(
                "Business profit",
                "RETRIEVAL_QUERY",
            )

    @patch("backend.rag.retrieve_documents")
    def test_invalid_question(self, mock_search):

        with self.assertRaises(RagError):

            ask_knowledge(" ")

        mock_search.assert_not_called()

    @patch("backend.rag.gemini_request")
    def test_empty_retrieval(self, mock_api):

        result = generate_answer(
            "What is revenue?",
            [],
        )

        self.assertIn(
            "could not find",
            result,
        )

        mock_api.assert_not_called()

    @patch("backend.rag.gemini_request")
    def test_answer_generation(self, mock_api):

        mock_api.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": (
                                    "Profit is revenue "
                                    "minus expenses."
                                )
                            }
                        ]
                    }
                }
            ]
        }

        result = generate_answer(
            "What is profit?",
            [
                {
                    "title": "Profit management",
                    "content": (
                        "Profit equals revenue "
                        "minus expenses."
                    ),
                }
            ],
        )

        self.assertEqual(
            result,
            "Profit is revenue minus expenses.",
        )

    @patch("backend.rag.generate_answer")
    @patch("backend.rag.retrieve_documents")
    def test_rag_pipeline(
        self,
        mock_search,
        mock_generate,
    ):

        mock_search.return_value = [
            {
                "id": "profit-management",
                "title": "Profit management",
                "content": (
                    "Revenue minus expenses."
                ),
                "similarity": 0.90,
            }
        ]

        mock_generate.return_value = (
            "Profit is revenue minus expenses."
        )

        result = ask_knowledge(
            "What is profit?"
        )

        self.assertEqual(
            len(result["references"]),
            1,
        )

        self.assertEqual(
            result["references"][0]["title"],
            "Profit management",
        )

        mock_search.assert_called_once_with(
            "What is profit?"
        )

        mock_generate.assert_called_once()


if __name__ == "__main__":

    unittest.main(verbosity=2)