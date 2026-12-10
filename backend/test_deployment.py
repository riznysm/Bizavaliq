from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

from fastapi.testclient import TestClient
from openpyxl import Workbook

from backend.auth_api import get_current_user
from backend.rag_api import app


ORIGIN = "http://127.0.0.1:8000"
UPLOAD_URL = "/api/datasets/upload"


class DeploymentTests(TestCase):
    def setUp(self):
        self.client = self.enterContext(TestClient(app, base_url=ORIGIN))

    def test_health_endpoints_distinguish_application_and_database(self):
        self.assertEqual(self.client.get("/health/live").status_code, 200)
        with patch("backend.api.get_connection", side_effect=ValueError("private value")):
            response = self.client.get("/health/ready")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"detail": "Database unavailable."})
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertEqual(response.headers["x-content-type-options"], "nosniff")

    def test_body_stream_without_content_length_is_limited(self):
        response = self.client.post(
            "/api/auth/login",
            headers={"Origin": ORIGIN, "Content-Type": "application/json"},
            content=(part for part in [b" " * 10_000, b" " * 10_000]),
        )
        self.assertEqual(response.status_code, 413)

    def test_history_requires_trusted_origin(self):
        response = self.client.post(
            "/api/analytics/history",
            headers={"Origin": "https://invalid.example"},
        )
        self.assertEqual(response.status_code, 403)

    def test_xlsx_upload_and_workbook_limits(self):
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.append(["name", "revenue", "expenses"])
        worksheet.append(["Tea", 120.50, 50.25])
        valid = BytesIO()
        workbook.save(valid)

        invalid = BytesIO()
        with ZipFile(invalid, "w") as bad_workbook:
            bad_workbook.writestr("unused", "missing workbook files")

        oversized = BytesIO()
        with ZipFile(oversized, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("sheet.xml", b" " * (33 * 1024 * 1024))

        app.dependency_overrides[get_current_user] = lambda: {"user_id": 7}
        self.addCleanup(app.dependency_overrides.pop, get_current_user)

        with patch("backend.upload_api.save_dataset", return_value=123) as save:
            for buffer, expected in [(valid, 201), (invalid, 400), (oversized, 400)]:
                with self.subTest(expected=expected, size=buffer.tell()):
                    response = self.client.post(
                        UPLOAD_URL,
                        headers={"Origin": ORIGIN},
                        data={"dataset_name": "Synthetic workbook"},
                        files={"file": ("products.xlsx", buffer.getvalue())},
                    )
                    self.assertEqual(response.status_code, expected)
            save.assert_called_once()
            self.assertEqual(save.call_args.kwargs["owner_user_id"], 7)
            self.assertEqual(str(save.call_args.args[1][0]["revenue"]), "120.5")
