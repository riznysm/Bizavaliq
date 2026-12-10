import unittest

from getpass import getpass

import httpx


BASE_URL = "http://127.0.0.1:8000"

FRONTEND_ORIGIN = "http://127.0.0.1:5173"

COOKIE_NAME = "bizavaliq_session"


def create_client():

    return httpx.Client(
        base_url=BASE_URL,
        timeout=30,
        trust_env=False,
        headers={
            "Origin": FRONTEND_ORIGIN,
            "Referer": FRONTEND_ORIGIN + "/",
            "Accept": "application/json",
        },
    )


class OwnershipTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.account_a = create_client()
        cls.account_b = create_client()

        cls.addClassCleanup(cls.account_a.close)
        cls.addClassCleanup(cls.account_b.close)

        cls.addClassCleanup(
            cls.logout_safely,
            cls.account_a,
        )

        cls.addClassCleanup(
            cls.logout_safely,
            cls.account_b,
        )

        print("\nBizavaliq Security Testing")
        print("-------------------------")

        health = cls.account_a.get("/")

        if health.status_code != 200:
            raise RuntimeError(
                "Backend is not available."
            )

        print("Backend connection successful.")

        print("\nAccount A")

        email_a = input("Email: ").strip()
        password_a = getpass("Password: ")

        cls.user_a = cls.login(
            cls.account_a,
            email_a,
            password_a,
        )

        del password_a

        print("\nAccount B")

        email_b = input("Email: ").strip()
        password_b = getpass("Password: ")

        cls.user_b = cls.login(
            cls.account_b,
            email_b,
            password_b,
        )

        del password_b

        if (
            cls.user_a["user_id"]
            == cls.user_b["user_id"]
        ):
            raise RuntimeError(
                "Use two different Bizavaliq accounts."
            )

        cls.datasets_a = cls.get_dataset_ids(
            cls.account_a
        )

        cls.datasets_b = cls.get_dataset_ids(
            cls.account_b
        )

        if not cls.datasets_a:
            raise RuntimeError(
                "Account A needs at least one dataset."
            )

        if not cls.datasets_b:
            raise RuntimeError(
                "Account B needs at least one dataset."
            )

        print("\nTest accounts prepared.")
        print("Account A datasets:", len(cls.datasets_a))
        print("Account B datasets:", len(cls.datasets_b))
        print()


    @staticmethod
    def login(client, email, password):

        response = client.post(
            "/api/auth/login",
            json={
                "email": email,
                "password": password,
            },
        )

        if response.status_code != 200:
            raise RuntimeError(
                f"Login failed: HTTP {response.status_code}"
            )

        profile = client.get("/api/auth/me")

        if profile.status_code != 200:
            raise RuntimeError(
                "Session verification failed."
            )

        user = profile.json()

        if (
            user["user_id"]
            != response.json()["user_id"]
        ):
            raise RuntimeError(
                "Authenticated identity mismatch."
            )

        print("Login successful.")

        return user


    @staticmethod
    def get_dataset_ids(client):

        response = client.get(
            "/api/datasets"
        )

        if response.status_code != 200:
            raise RuntimeError(
                "Dataset list could not be retrieved."
            )

        datasets = response.json()["datasets"]

        return {
            item["dataset_id"]
            for item in datasets
        }


    @staticmethod
    def logout_safely(client):

        try:
            client.post("/api/auth/logout")

        except httpx.RequestError:
            pass


    def test_01_unauthenticated_dataset_list(self):

        with create_client() as anonymous:

            response = anonymous.get(
                "/api/datasets"
            )

            self.assertEqual(
                response.status_code,
                401,
            )


    def test_02_unauthenticated_dataset_report(self):

        with create_client() as anonymous:

            dataset_id = next(
                iter(self.datasets_a)
            )

            response = anonymous.get(
                f"/api/datasets/{dataset_id}/analytics"
            )

            self.assertEqual(
                response.status_code,
                401,
            )


    def test_03_account_identity_isolation(self):

        response_a = self.account_a.get(
            "/api/auth/me"
        )

        response_b = self.account_b.get(
            "/api/auth/me"
        )

        self.assertEqual(
            response_a.status_code,
            200,
        )

        self.assertEqual(
            response_b.status_code,
            200,
        )

        self.assertEqual(
            response_a.json()["user_id"],
            self.user_a["user_id"],
        )

        self.assertEqual(
            response_b.json()["user_id"],
            self.user_b["user_id"],
        )

        self.assertNotEqual(
            response_a.json()["user_id"],
            response_b.json()["user_id"],
        )


    def test_04_dataset_list_isolation(self):

        current_a = self.get_dataset_ids(
            self.account_a
        )

        current_b = self.get_dataset_ids(
            self.account_b
        )

        self.assertTrue(current_a)
        self.assertTrue(current_b)

        self.assertTrue(
            current_a.isdisjoint(current_b),
            "Dataset lists overlap between accounts.",
        )


    def test_05_account_a_own_datasets(self):

        for dataset_id in self.datasets_a:

            with self.subTest(dataset_id=dataset_id):

                response = self.account_a.get(
                    f"/api/datasets/{dataset_id}/analytics"
                )

                self.assertEqual(
                    response.status_code,
                    200,
                )

                self.assertEqual(
                    response.json()["dataset_id"],
                    dataset_id,
                )


    def test_06_account_b_own_datasets(self):

        for dataset_id in self.datasets_b:

            with self.subTest(dataset_id=dataset_id):

                response = self.account_b.get(
                    f"/api/datasets/{dataset_id}/analytics"
                )

                self.assertEqual(
                    response.status_code,
                    200,
                )

                self.assertEqual(
                    response.json()["dataset_id"],
                    dataset_id,
                )


    def test_07_account_a_cannot_read_b(self):

        for dataset_id in self.datasets_b:

            with self.subTest(dataset_id=dataset_id):

                response = self.account_a.get(
                    f"/api/datasets/{dataset_id}/analytics"
                )

                self.assertEqual(
                    response.status_code,
                    404,
                    "Account A accessed another account's dataset.",
                )


    def test_08_account_b_cannot_read_a(self):

        for dataset_id in self.datasets_a:

            with self.subTest(dataset_id=dataset_id):

                response = self.account_b.get(
                    f"/api/datasets/{dataset_id}/analytics"
                )

                self.assertEqual(
                    response.status_code,
                    404,
                    "Account B accessed another account's dataset.",
                )


    def test_09_invalid_dataset_id(self):

        for dataset_id in (0, -1, 2147483648):

            with self.subTest(dataset_id=dataset_id):

                response = self.account_a.get(
                    f"/api/datasets/{dataset_id}/analytics"
                )

                self.assertEqual(
                    response.status_code,
                    400,
                )


    def test_10_untrusted_origin(self):

        with create_client() as client:

            response = client.post(
                "/api/auth/login",

                headers={
                    "Origin": "https://untrusted.example"
                },

                json={
                    "email": "test@example.com",
                    "password": "invalid-test-password",
                },
            )

            self.assertEqual(
                response.status_code,
                403,
            )


    def test_11_private_response_cache_control(self):

        dataset_id = next(
            iter(self.datasets_a)
        )

        paths = [
            "/api/auth/me",
            "/api/datasets",
            f"/api/datasets/{dataset_id}/analytics",
        ]

        for path in paths:

            with self.subTest(path=path):

                response = self.account_a.get(path)

                self.assertEqual(
                    response.status_code,
                    200,
                )

                cache_control = response.headers.get(
                    "Cache-Control",
                    "",
                )

                self.assertIn(
                    "no-store",
                    cache_control.lower(),
                )


    def test_12_logout_revokes_session(self):

        token = self.account_b.cookies.get(
            COOKIE_NAME
        )

        self.assertTrue(
            token,
            "Session cookie is missing.",
        )

        response = self.account_b.post(
            "/api/auth/logout"
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        profile = self.account_b.get(
            "/api/auth/me"
        )

        self.assertEqual(
            profile.status_code,
            401,
        )

        # Confirm that the old session token
        # is invalid even if retained by a client.

        with create_client() as previous_session:

            previous_session.cookies.set(
                COOKIE_NAME,
                token,
            )

            profile = previous_session.get(
                "/api/auth/me"
            )

            self.assertEqual(
                profile.status_code,
                401,
            )

        # Account A must remain signed in.

        profile_a = self.account_a.get(
            "/api/auth/me"
        )

        self.assertEqual(
            profile_a.status_code,
            200,
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)