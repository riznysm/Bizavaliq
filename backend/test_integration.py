import getpass
import os
import unittest

import httpx


BASE_URL = os.getenv(
    "BIZAVALIQ_TEST_URL",
    "http://127.0.0.1:8000",
)

FRONTEND_ORIGIN = os.getenv(
    "BIZAVALIQ_TEST_ORIGIN",
    "http://127.0.0.1:5173",
).rstrip("/")

LOGIN_PATH = "/api/auth/login"
LOGOUT_PATH = "/api/auth/logout"


def describe_error(response):

    try:

        body = response.json()

        detail = body.get(
            "detail",
            "No additional details",
        )

    except (ValueError, AttributeError):

        detail = "No JSON error details"

    return (
        f"HTTP {response.status_code}: "
        f"{str(detail)[:300]}"
    )


class IntegrationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.client = httpx.Client(

            base_url=BASE_URL,

            timeout=120,

            headers={

                "Origin": FRONTEND_ORIGIN,

                "Referer": (
                    FRONTEND_ORIGIN + "/"
                ),

                "Accept": "application/json",

            },
        )

        cls.addClassCleanup(
            cls.client.close
        )

        response = cls.client.get(
            "/openapi.json"
        )

        response.raise_for_status()

        paths = response.json()["paths"]

        required_paths = [

            LOGIN_PATH,

            LOGOUT_PATH,

            "/api/analytics/demo",

            "/api/analytics/history",

            "/api/knowledge/ask",

        ]

        for path in required_paths:

            if path not in paths:

                raise RuntimeError(
                    f"Required API route missing: {path}"
                )

        print(
            "\nBackend connection successful."
        )

        print(
            f"Frontend origin: {FRONTEND_ORIGIN}"
        )

        cls.email = input(
            "Enter test account email: "
        ).strip()

        cls.password = getpass.getpass(
            "Enter test account password: "
        )

        # Verify login before running all tests.

        response = cls.client.post(

            LOGIN_PATH,

            json={

                "email": cls.email,

                "password": cls.password,

            },
        )

        if not response.is_success:

            raise RuntimeError(

                "Initial login verification failed. "

                + describe_error(response)

            )

        if not cls.client.cookies:

            raise RuntimeError(

                "Login succeeded, but no session "
                "cookie was received."

            )

        response = cls.client.post(
            LOGOUT_PATH
        )

        if not response.is_success:

            raise RuntimeError(

                "Initial logout verification failed. "

                + describe_error(response)

            )

        cls.client.cookies.clear()

        print(
            "Login and logout verification successful.\n"
        )


    def sign_in(self):

        self.client.cookies.clear()

        response = self.client.post(

            LOGIN_PATH,

            json={

                "email": self.email,

                "password": self.password,

            },
        )

        self.assertTrue(

            response.is_success,

            describe_error(response),

        )

        self.assertTrue(

            bool(self.client.cookies),

            "No session cookie received.",

        )


    def sign_out(self):

        response = self.client.post(
            LOGOUT_PATH
        )

        self.assertTrue(

            response.is_success,

            describe_error(response),

        )


    def test_01_unauthenticated_access(self):

        self.client.cookies.clear()

        response = self.client.get(
            "/api/analytics/demo"
        )

        self.assertEqual(

            response.status_code,

            401,

            describe_error(response),

        )


    def test_02_authenticated_analytics(self):

        self.sign_in()

        try:

            response = self.client.get(

                "/api/analytics/demo",

                params={"months": 6},

            )

            self.assertEqual(

                response.status_code,

                200,

                describe_error(response),

            )

            data = response.json()

            self.assertEqual(

                len(
                    data["forecast"]["predictions"]
                ),

                6,

            )

            self.assertIn(
                "anomalies",
                data,
            )

            self.assertIn(
                "recommendations",
                data,
            )

        finally:

            self.sign_out()


    def test_03_invalid_forecast_period(self):

        self.sign_in()

        try:

            response = self.client.get(

                "/api/analytics/demo",

                params={"months": 99},

            )

            self.assertEqual(

                response.status_code,

                422,

                describe_error(response),

            )

        finally:

            self.sign_out()


    def test_04_invalid_csv_upload(self):

        self.sign_in()

        try:

            response = self.client.post(

                "/api/analytics/history",

                files={

                    "file": (

                        "invalid.csv",

                        b"invalid,columns\n1,2",

                        "text/csv",

                    )

                },

            )

            self.assertEqual(

                response.status_code,

                422,

                describe_error(response),

            )

        finally:

            self.sign_out()


    def test_05_ai_consent_required(self):

        self.sign_in()

        try:

            response = self.client.post(

                "/api/knowledge/ask",

                json={

                    "question": "What is profit?",

                    "consent": False,

                },

            )

            self.assertEqual(

                response.status_code,

                400,

                describe_error(response),

            )

        finally:

            self.sign_out()


    def test_06_logout_protection(self):

        self.sign_in()

        original_cookies = httpx.Cookies(
            self.client.cookies
        )

        self.sign_out()

        self.client.cookies.clear()

        self.client.cookies.update(
            original_cookies
        )

        try:

            response = self.client.get(
                "/api/analytics/demo"
            )

            self.assertEqual(

                response.status_code,

                401,

                describe_error(response),

            )

        finally:

            self.client.cookies.clear()


    @unittest.skipUnless(

        os.getenv("BIZAVALIQ_LIVE_AI") == "1",

        "Live Gemini testing disabled",

    )
    def test_07_live_rag(self):

        self.sign_in()

        try:

            response = self.client.post(

                "/api/knowledge/ask",

                json={

                    "question": "What is profit?",

                    "consent": True,

                },

            )

            self.assertEqual(

                response.status_code,

                200,

                describe_error(response),

            )

            data = response.json()

            self.assertTrue(
                data["answer"].strip()
            )

            self.assertGreater(

                len(data["references"]),

                0,

            )

        finally:

            self.sign_out()


if __name__ == "__main__":

    unittest.main(verbosity=2)