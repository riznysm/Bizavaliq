import json
import os
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from fastapi import HTTPException

from backend.ml import forecasting
from backend.ml.prepare_sales_data import (
    generate_historical_data,
)
from backend.ml_api import ask_gemini


class ForecastTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()

        self.data_path = (
            Path(self.temp.name)
            / "historical_sales.csv"
        )

        generate_historical_data().to_csv(
            self.data_path,
            index=False,
        )

        self.path_patch = patch.object(
            forecasting,
            "DATA_PATH",
            self.data_path,
        )

        self.path_patch.start()

        self.addCleanup(self.temp.cleanup)
        self.addCleanup(self.path_patch.stop)

    def test_six_month_forecast(self):
        result = forecasting.build_forecast(6)

        self.assertEqual(
            len(result["forecast"]),
            6,
        )

    def test_twelve_month_forecast(self):
        result = forecasting.build_forecast(12)

        self.assertEqual(
            len(result["forecast"]),
            12,
        )

    def test_model_metrics(self):
        result = forecasting.build_forecast(6)

        metrics = result["metrics"]

        self.assertGreaterEqual(
            metrics["mae"],
            0,
        )

        self.assertGreaterEqual(
            metrics["rmse"],
            0,
        )

    def test_invalid_forecast_period(self):
        with self.assertRaises(ValueError):
            forecasting.build_forecast(0)

        with self.assertRaises(ValueError):
            forecasting.build_forecast(13)


class AssistantTests(unittest.TestCase):

    @patch.dict(
        os.environ,
        {"GEMINI_API_KEY": ""},
    )
    def test_missing_api_key(self):

        with self.assertRaises(HTTPException) as error:
            ask_gemini("Summarize business performance.")

        self.assertEqual(
            error.exception.status_code,
            503,
        )

    @patch.dict(
        os.environ,
        {"GEMINI_API_KEY": "test-key"},
    )
    @patch("backend.ml_api.urlopen")
    def test_successful_ai_response(self, mock_urlopen):

        response_data = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": "The sample business is profitable."
                            }
                        ]
                    }
                }
            ]
        }

        mock_urlopen.return_value.__enter__.return_value.read.return_value = (
            json.dumps(response_data).encode("utf-8")
        )

        answer = ask_gemini(
            "Summarize business performance."
        )

        self.assertEqual(
            answer,
            "The sample business is profitable.",
        )

    @patch.dict(
        os.environ,
        {"GEMINI_API_KEY": "test-key"},
    )
    @patch("backend.ml_api.urlopen")
    def test_api_usage_limit(self, mock_urlopen):

        mock_urlopen.side_effect = HTTPError(
            url="https://example.com",
            code=429,
            msg="Too many requests",
            hdrs=None,
            fp=None,
        )

        with self.assertRaises(HTTPException) as error:
            ask_gemini("Summarize business performance.")

        self.assertEqual(
            error.exception.status_code,
            429,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)