
import os
import unittest

from uuid import uuid4
from decimal import Decimal
from io import BytesIO
from unittest.mock import patch

from openpyxl import Workbook

from fastapi.testclient import TestClient

from backend.api import app

from backend.database import get_connection

from backend.session_repository import (
    generate_session_token,
    hash_session_token
)


BASE_URL = "http://127.0.0.1:8000"

TRUSTED_ORIGIN = "http://127.0.0.1:5173"

UNTRUSTED_ORIGIN = "https://untrusted.example.com"

COOKIE_NAME = "bizavaliq_session"

TEST_PASSWORD = "BizavaliqTest123!"


SAMPLE_CSV = (
    "name,revenue,expenses\n"
    "Rice,80000,60000\n"
    "Milk,45000,30000\n"
    "Biscuits,35000,20000\n"
    "Sugar,25000,30000\n"
    "Tea,90000,40000\n"
).encode("utf-8")


class ApiIntegrationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        # Safety check before creating test records.

        if os.environ.get("DB_NAME") != "bizavaliq_test_db":

            raise RuntimeError(
                "Tests require DB_NAME=bizavaliq_test_db."
            )


        with get_connection() as connection:

            with connection.cursor() as cursor:

                cursor.execute(
                    "SELECT current_database();"
                )

                database_name = cursor.fetchone()[0]


        if database_name != "bizavaliq_test_db":

            raise RuntimeError(
                "Refusing to test against a non-test database."
            )


        # Create unique accounts for this test run.

        run_id = uuid4().hex

        cls.email_a = (
            f"owner-a-{run_id}@example.com"
        )

        cls.email_b = (
            f"owner-b-{run_id}@example.com"
        )

        cls.user_ids = []

        cls.dataset_ids = []


        for name, email in [

            ("Test Owner A", cls.email_a),

            ("Test Owner B", cls.email_b)

        ]:

            with TestClient(
                app,
                base_url=BASE_URL
            ) as client:


                registration = client.post(

                    "/api/auth/register",

                    json={
                        "full_name": name,
                        "email": email,
                        "password": TEST_PASSWORD
                    },

                    headers={
                        "Origin": TRUSTED_ORIGIN
                    }

                )


                if registration.status_code != 201:

                    raise RuntimeError(
                        "Test account registration failed: "
                        f"{registration.status_code}"
                    )


                cls.user_ids.append(
                    registration.json()["user_id"]
                )


                login = client.post(

                    "/api/auth/login",

                    json={
                        "email": email,
                        "password": TEST_PASSWORD
                    },

                    headers={
                        "Origin": TRUSTED_ORIGIN
                    }

                )


                if login.status_code != 200:

                    raise RuntimeError(
                        "Test account login failed: "
                        f"{login.status_code}"
                    )


                upload = client.post(

                    "/api/datasets/upload",

                    data={
                        "dataset_name":
                            f"{name} Sales"
                    },

                    files={
                        "file": (
                            "sales.csv",
                            SAMPLE_CSV,
                            "text/csv"
                        )
                    },

                    headers={
                        "Origin": TRUSTED_ORIGIN
                    }

                )


                if upload.status_code != 201:

                    raise RuntimeError(
                        "Test dataset upload failed: "
                        f"{upload.status_code}"
                    )


                cls.dataset_ids.append(
                    upload.json()["dataset_id"]
                )


                client.post(
                    "/api/auth/logout",
                    headers={
                        "Origin": TRUSTED_ORIGIN
                    }
                )


        cls.user_a_id = cls.user_ids[0]

        cls.user_b_id = cls.user_ids[1]

        cls.dataset_a_id = cls.dataset_ids[0]

        cls.dataset_b_id = cls.dataset_ids[1]


    def setUp(self):

        self.client = self.enterContext(

            TestClient(
                app,
                base_url=BASE_URL
            )

        )


    def login(self, email):

        response = self.client.post(

            "/api/auth/login",

            json={
                "email": email,
                "password": TEST_PASSWORD
            },

            headers={
                "Origin": TRUSTED_ORIGIN
            }

        )

        self.assertEqual(
            response.status_code,
            200
        )

        return response


    def upload(self, data=None, origin=TRUSTED_ORIGIN):

        return self.client.post(

            "/api/datasets/upload",

            data=data or {
                "dataset_name": "Security Test Sales"
            },

            files={
                "file": (
                    "sales.csv",
                    SAMPLE_CSV,
                    "text/csv"
                )
            },

            headers={
                "Origin": origin
            }

        )


    def test_01_unauthenticated_endpoints(self):

        paths = [

            "/api/auth/me",

            "/api/datasets",

            f"/api/datasets/{self.dataset_a_id}/analytics"

        ]


        for path in paths:

            with self.subTest(path=path):

                response = self.client.get(path)

                self.assertEqual(
                    response.status_code,
                    401
                )


        upload = self.upload()

        self.assertEqual(
            upload.status_code,
            401
        )


    def test_02_duplicate_registration(self):

        response = self.client.post(

            "/api/auth/register",

            json={
                "full_name": "Duplicate User",
                "email": self.email_a,
                "password": TEST_PASSWORD
            },

            headers={
                "Origin": TRUSTED_ORIGIN
            }

        )

        self.assertEqual(
            response.status_code,
            400
        )


    def test_03_short_password_rejected(self):

        short_password = "Ab123!!"

        response = self.client.post(

            "/api/auth/register",

            json={
                "full_name": "Invalid Account",
                "email": "invalid@example.com",
                "password": short_password
            },

            headers={
                "Origin": TRUSTED_ORIGIN
            }

        )

        self.assertEqual(
            response.status_code,
            422
        )

        self.assertNotIn(
            short_password,
            response.text
        )


    def test_04_incorrect_password(self):

        response = self.client.post(

            "/api/auth/login",

            json={
                "email": self.email_a,
                "password": "IncorrectPassword!"
            },

            headers={
                "Origin": TRUSTED_ORIGIN
            }

        )

        self.assertEqual(
            response.status_code,
            401
        )

        self.assertIsNone(
            self.client.cookies.get(COOKIE_NAME)
        )


    def test_05_login_profile_and_cookie(self):

        response = self.login(self.email_a)

        cookie_header = response.headers.get(
            "set-cookie", ""
        ).lower()


        self.assertIn(
            "httponly",
            cookie_header
        )

        self.assertIn(
            "samesite=strict",
            cookie_header
        )

        self.assertIn(
            "max-age=28800",
            cookie_header
        )


        profile = self.client.get(
            "/api/auth/me"
        )

        self.assertEqual(
            profile.status_code,
            200
        )

        self.assertEqual(
            profile.json()["user_id"],
            self.user_a_id
        )

        self.assertNotIn(
            "password_hash",
            profile.json()
        )

        self.assertNotIn(
            "password",
            profile.json()
        )

        self.assertEqual(
            profile.headers.get("cache-control"),
            "no-store"
        )


    def test_06_dataset_library_is_private(self):

        self.login(self.email_a)

        response = self.client.get(
            "/api/datasets"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        dataset_ids = {

            dataset["dataset_id"]

            for dataset in response.json()["datasets"]

        }

        self.assertIn(
            self.dataset_a_id,
            dataset_ids
        )

        self.assertNotIn(
            self.dataset_b_id,
            dataset_ids
        )


    def test_07_own_dataset_analytics(self):

        self.login(self.email_a)

        response = self.client.get(
            f"/api/datasets/{self.dataset_a_id}/analytics"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        report = response.json()["report"]


        self.assertEqual(
            report["total_products"],
            5
        )

        self.assertEqual(
            Decimal(str(report["total_revenue"])),
            Decimal("275000.00")
        )

        self.assertEqual(
            Decimal(str(report["total_expenses"])),
            Decimal("180000.00")
        )

        self.assertEqual(
            Decimal(str(report["total_profit"])),
            Decimal("95000.00")
        )

        self.assertEqual(
            Decimal(str(report["profit_margin"])),
            Decimal("34.55")
        )

        self.assertIn(
            "Sugar",
            report["loss_products"]
        )

        self.assertEqual(
            response.headers.get("cache-control"),
            "no-store"
        )


    def test_08_other_users_dataset_blocked(self):

        self.login(self.email_b)

        response = self.client.get(
            f"/api/datasets/{self.dataset_a_id}/analytics"
        )

        self.assertEqual(
            response.status_code,
            404
        )

        self.assertNotIn(
            "report",
            response.json()
        )


        library = self.client.get(
            "/api/datasets"
        )

        self.assertEqual(
            library.status_code,
            200
        )

        ids = {

            dataset["dataset_id"]

            for dataset in library.json()["datasets"]

        }

        self.assertIn(
            self.dataset_b_id,
            ids
        )

        self.assertNotIn(
            self.dataset_a_id,
            ids
        )


    def test_09_forged_owner_id_ignored(self):

        self.login(self.email_a)

        response = self.upload(

            data={
                "dataset_name": "Ownership Test",
                "owner_user_id": str(self.user_b_id)
            }

        )

        self.assertEqual(
            response.status_code,
            201
        )

        dataset_id = response.json()["dataset_id"]


        with get_connection() as connection:

            with connection.cursor() as cursor:

                cursor.execute(

                    """
                    SELECT owner_user_id

                    FROM public.datasets

                    WHERE dataset_id = %s;
                    """,

                    (dataset_id,)

                )

                owner = cursor.fetchone()[0]


        self.assertEqual(
            owner,
            self.user_a_id
        )


        self.login(self.email_b)

        report = self.client.get(
            f"/api/datasets/{dataset_id}/analytics"
        )

        self.assertEqual(
            report.status_code,
            404
        )


    def test_10_untrusted_origin_blocked(self):

        response = self.client.post(

            "/api/auth/login",

            json={
                "email": self.email_a,
                "password": TEST_PASSWORD
            },

            headers={
                "Origin": UNTRUSTED_ORIGIN
            }

        )

        self.assertEqual(
            response.status_code,
            403
        )


        self.login(self.email_a)


        upload = self.upload(
            origin=UNTRUSTED_ORIGIN
        )

        self.assertEqual(
            upload.status_code,
            403
        )


        logout = self.client.post(

            "/api/auth/logout",

            headers={
                "Origin": UNTRUSTED_ORIGIN
            }

        )

        self.assertEqual(
            logout.status_code,
            403
        )


        profile = self.client.get(
            "/api/auth/me"
        )

        self.assertEqual(
            profile.status_code,
            200
        )


    def test_11_missing_origin_blocked(self):

        response = self.client.post(

            "/api/auth/login",

            json={
                "email": self.email_a,
                "password": TEST_PASSWORD
            }

        )

        self.assertEqual(
            response.status_code,
            403
        )


    def test_12_expired_session_rejected(self):

        token = generate_session_token()

        token_hash = hash_session_token(token)


        with get_connection() as connection:

            with connection.cursor() as cursor:

                cursor.execute(

                    """
                    INSERT INTO public.user_sessions (
                        user_id,
                        token_hash,
                        created_at,
                        expires_at
                    )

                    VALUES (
                        %s,
                        %s,
                        CURRENT_TIMESTAMP
                            - INTERVAL '9 hours',

                        CURRENT_TIMESTAMP
                            - INTERVAL '1 hour'
                    );
                    """,

                    (
                        self.user_a_id,
                        token_hash
                    )

                )


        response = self.client.get(

            "/api/auth/me",

            headers={
                "Cookie": f"{COOKIE_NAME}={token}"
            }

        )

        self.assertEqual(
            response.status_code,
            401
        )


    def test_13_logout_revokes_session(self):

        self.login(self.email_a)

        token = self.client.cookies.get(
            COOKIE_NAME
        )

        self.assertIsNotNone(token)


        logout = self.client.post(

            "/api/auth/logout",

            headers={
                "Origin": TRUSTED_ORIGIN
            }

        )

        self.assertEqual(
            logout.status_code,
            200
        )


        profile = self.client.get(
            "/api/auth/me"
        )

        self.assertEqual(
            profile.status_code,
            401
        )


        # Attempt to reuse the revoked session.

        replay = self.client.get(

            "/api/auth/me",

            headers={
                "Cookie": f"{COOKIE_NAME}={token}"
            }

        )

        self.assertEqual(
            replay.status_code,
            401
        )


    def test_14_session_token_rotation(self):

        self.login(self.email_a)

        previous_token = self.client.cookies.get(
            COOKIE_NAME
        )


        self.login(self.email_a)

        new_token = self.client.cookies.get(
            COOKIE_NAME
        )


        self.assertTrue(
            previous_token is not None
            and new_token is not None
            and previous_token != new_token
        )


        with TestClient(
            app,
            base_url=BASE_URL
        ) as replay_client:


            replay = replay_client.get(

                "/api/auth/me",

                headers={
                    "Cookie":
                        f"{COOKIE_NAME}={previous_token}"
                }

            )

            self.assertEqual(
                replay.status_code,
                401
            )


    def test_15_cors_preflight(self):

        response = self.client.options(

            "/api/auth/login",

            headers={

                "Origin": TRUSTED_ORIGIN,

                "Access-Control-Request-Method":
                    "POST",

                "Access-Control-Request-Headers":
                    "content-type"

            }

        )


        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(

            response.headers.get(
                "access-control-allow-origin"
            ),

            TRUSTED_ORIGIN

        )

        self.assertEqual(

            response.headers.get(
                "access-control-allow-credentials"
            ),

            "true"

        )


    def tearDown(self):

        self.client.post(

            "/api/auth/logout",

            headers={
                "Origin": TRUSTED_ORIGIN
            }

        )


    def test_xlsx_import_persists_exact_amounts_for_owner(self):
        self.login(self.email_a)
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.append(["name", "revenue", "expenses"])
        worksheet.append(["Tea", 120.50, 50.25])
        data = BytesIO()
        workbook.save(data)

        created = self.client.post(
            "/api/datasets/upload",
            data={"dataset_name": "Workbook test sales"},
            files={"file": ("products.xlsx", data.getvalue())},
            headers={"Origin": TRUSTED_ORIGIN},
        )
        self.assertEqual(created.status_code, 201)
        analytics_url = created.json()["analytics_url"]
        report = self.client.get(analytics_url)
        self.assertEqual(report.status_code, 200)
        self.assertEqual(Decimal(report.json()["report"]["total_profit"]), Decimal("70.25"))

        self.login(self.email_b)
        self.assertEqual(self.client.get(analytics_url).status_code, 404)


    def test_demo_capacity_rejects_registration_at_limit(self):
        with patch("backend.account_repository.DEMO_MODE", True), patch(
            "backend.account_repository.DEMO_ACCOUNT_LIMIT", 1
        ):
            response = self.client.post(
                "/api/auth/register",
                json={
                    "full_name": "Capacity Test",
                    "email": f"capacity-{uuid4()}@example.com",
                    "password": TEST_PASSWORD,
                },
                headers={"Origin": TRUSTED_ORIGIN},
            )
        self.assertEqual(response.status_code, 409)
        self.assertIn("account limit", response.json()["detail"])

    def test_demo_capacity_rejects_excess_products_and_datasets(self):
        self.login(self.email_a)
        with patch("backend.repository.DEMO_MODE", True):
            with patch("backend.repository.DEMO_PRODUCT_LIMIT", 1):
                products = self.upload()
            with patch("backend.repository.DEMO_DATASET_LIMIT", 1):
                datasets = self.upload()
        self.assertEqual(products.status_code, 409)
        self.assertIn("products", products.json()["detail"])
        self.assertEqual(datasets.status_code, 409)
        self.assertIn("datasets", datasets.json()["detail"])


if __name__ == "__main__":

    unittest.main()
