import unittest

import numpy as np
import pandas as pd

from backend.ml.business_analysis import (
    analyze,
    read_csv,
)


class BusinessAnalysisTests(unittest.TestCase):

    def setUp(self):

        self.dates = pd.date_range(
            "2023-01-01",
            periods=36,
            freq="MS",
        )

        self.data = pd.DataFrame({
            "date": self.dates.strftime(
                "%Y-%m-%d"
            ),

            "name": "Laptop",

            "revenue": (
                100000
                + np.arange(36) * 2000
            ),

            "expenses": (
                60000
                + np.arange(36) * 1000
            ),
        })


    def test_forecasting(self):

        result = analyze(self.data, 6)

        self.assertEqual(
            len(result["forecast"]["predictions"]),
            6,
        )

        self.assertGreaterEqual(
            result["forecast"]["average_error"],
            0,
        )


    def test_twelve_month_forecast(self):

        result = analyze(self.data, 12)

        self.assertEqual(
            len(result["forecast"]["predictions"]),
            12,
        )


    def test_anomaly_detection(self):

        data = self.data.copy()

        data.loc[25, "expenses"] = 1200000

        result = analyze(data)

        expected_date = self.dates[
            25
        ].strftime("%Y-%m-%d")

        self.assertTrue(
            any(
                item["date"] == expected_date
                for item in result["anomalies"]
            )
        )


    def test_recommendations(self):

        result = analyze(self.data)

        self.assertGreater(
            len(result["recommendations"]),
            0,
        )


    def test_insufficient_history(self):

        with self.assertRaises(ValueError):

            analyze(
                self.data.iloc[:12]
            )


    def test_missing_month(self):

        with self.assertRaises(ValueError):

            analyze(
                self.data.drop(index=10)
            )


    def test_negative_revenue(self):

        data = self.data.copy()

        data.loc[0, "revenue"] = -1000

        with self.assertRaises(ValueError):

            analyze(data)


    def test_duplicate_records(self):

        data = pd.concat([
            self.data,
            self.data.iloc[:1],
        ])

        with self.assertRaises(ValueError):

            analyze(data)


    def test_csv_upload(self):

        raw = self.data.to_csv(
            index=False
        ).encode("utf-8")

        data = read_csv(raw)

        result = analyze(data)

        self.assertEqual(
            len(result["history"]),
            36,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)