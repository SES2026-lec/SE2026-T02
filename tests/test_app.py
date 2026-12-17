import os
import sys
import types
import unittest
from unittest.mock import Mock, patch

from flask import Blueprint, Flask

import admin
from views.admin_views import bp as admin_bp


class AdminFeatureTests(unittest.TestCase):
    def setUp(self):
        self.user = {
            "user_id": 1,
            "name": "管理者",
            "email": "admin@example.test",
        }
        self.fake_users = types.ModuleType("users")
        self.fake_users.list_users = Mock(
            return_value=[
                {
                    "user_id": 1,
                    "name": "利用者",
                    "email": "reader@example.test",
                    "created_at": "2026-12-17 10:00",
                }
            ]
        )
        self.fake_users.get_user = Mock(
            return_value={
                "user_id": 1,
                "name": "利用者",
                "email": "reader@example.test",
                "created_at": "2026-12-17 10:00",
            }
        )
        self.fake_seats = types.ModuleType("seats")
        self.fake_seats.get_reservations_by_date = Mock(
            return_value=[
                {
                    "reservation_id": 8,
                    "user_id": 1,
                    "seat_id": "A-01",
                    "date": "2026-12-18",
                    "start": "10:00",
                    "end": "11:00",
                    "status": "reserved",
                }
            ]
        )
        self.fake_seats.cancel_reservation = Mock(return_value=True)
        self.fake_crowd = types.ModuleType("crowd")
        self.fake_crowd.get_crowd_by_hour = Mock(
            return_value=[
                {"time": "09:00", "rate": 0.25, "level": "空いている"}
            ]
        )
        self.fake_books = types.ModuleType("books")
        self.fake_books.add_book = Mock(return_value=4)
        self.modules_patch = patch.dict(
            sys.modules,
            {
                "users": self.fake_users,
                "seats": self.fake_seats,
                "crowd": self.fake_crowd,
                "books": self.fake_books,
            },
        )
        self.modules_patch.start()
        self.addCleanup(self.modules_patch.stop)
        self.environment_patch = patch.dict(
            os.environ, {"ADMIN_EMAILS": "admin@example.test"}
        )
        self.environment_patch.start()
        self.addCleanup(self.environment_patch.stop)

        self.app = Flask(
            __name__,
            template_folder=os.path.join(
                os.path.dirname(os.path.dirname(__file__)), "templates"
            ),
        )
        self.app.secret_key = "admin-test-secret"
        self.app.register_blueprint(admin_bp)
        self._register_link_blueprints()
        self.client = self.app.test_client()

    def _register_link_blueprints(self):
        endpoints = {
            "home": ["home"],
            "seats": ["seats_page"],
            "crowd": ["crowd_page"],
            "books": ["search"],
            "map": ["floor_map"],
            "wifi": ["wifi"],
            "reservation": ["history"],
            "study": ["study_page"],
            "profile": ["profile"],
            "login": ["logout"],
        }
        for name, functions in endpoints.items():
            blueprint = Blueprint(name, __name__)
            for function in functions:
                blueprint.add_url_rule(
                    f"/test-links/{name}/{function}",
                    endpoint=function,
                    view_func=lambda: "",
                )
            self.app.register_blueprint(blueprint)

    def _login_as_admin(self):
        with self.client.session_transaction() as session:
            session["user"] = self.user

    def test_is_admin_normalizes_configured_email_addresses(self):
        with patch.dict(
            os.environ, {"ADMIN_EMAILS": " staff@example.test, ADMIN@EXAMPLE.TEST "}
        ):
            self.assertTrue(admin.is_admin({"email": "admin@example.test"}))
            self.assertTrue(admin.is_admin({"email": "STAFF@example.test"}))
            self.assertFalse(admin.is_admin({"email": "other@example.test"}))
            self.assertFalse(admin.is_admin(None))
        with patch.dict(os.environ, {"ADMIN_EMAILS": ""}):
            self.assertFalse(admin.is_admin(self.user))

    def test_non_admin_is_redirected_to_home(self):
        response = self.client.get("/admin")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/test-links/home/home")

    def test_admin_can_view_users_reservations_and_crowd(self):
        self._login_as_admin()
        response = self.client.get("/admin?date=2026-12-18")
        self.assertEqual(response.status_code, 200)
        page = response.get_data(as_text=True)
        self.assertIn("利用者一覧", page)
        self.assertIn("reader@example.test", page)
        self.assertIn("A-01", page)
        self.assertIn("09:00", page)

    def test_admin_can_cancel_reservation_and_add_book(self):
        self._login_as_admin()
        response = self.client.post(
            "/admin",
            data={
                "action": "cancel_reservation",
                "reservation_id": "8",
                "confirm": "yes",
                "date": "2026-12-18",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("予約を取り消しました", response.get_data(as_text=True))
        self.fake_seats.cancel_reservation.assert_called_once_with("8")

        response = self.client.post(
            "/admin",
            data={
                "action": "add_book",
                "title": "架空の学習本",
                "author": "著者",
                "publisher": "出版社",
                "year": "2025",
                "isbn": "9780000000000",
                "shelf": "A-01",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("本を追加しました", response.get_data(as_text=True))
        self.fake_books.add_book.assert_called_once_with(
            "架空の学習本",
            "著者",
            "出版社",
            "2025",
            "9780000000000",
            "A-01",
        )

    def test_admin_actions_require_valid_input_or_confirmation(self):
        self._login_as_admin()
        response = self.client.post(
            "/admin",
            data={"action": "cancel_reservation", "reservation_id": "8"},
        )
        self.assertIn("確認欄", response.get_data(as_text=True))
        self.fake_seats.cancel_reservation.assert_not_called()

        response = self.client.post(
            "/admin",
            data={"action": "add_book", "title": "未完成"},
        )
        self.assertIn("すべて入力", response.get_data(as_text=True))
        self.fake_books.add_book.assert_not_called()


if __name__ == "__main__":
    unittest.main()
