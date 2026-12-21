"""
Simple login tests using Python's built-in unittest.

Run from the project folder:
    python -m unittest tests.test_login -v
"""
import unittest
from unittest.mock import patch
from werkzeug.security import generate_password_hash
from app import create_app
from app.models.usermodel import User


FAKE_USER = {
    "id": 2,
    "name": "Test User",
    "email": "user@test.com",
    "password": generate_password_hash("user123"),
    "role": "user",
}

FAKE_ADMIN = {
    "id": 1,
    "name": "Admin",
    "email": "admin@test.com",
    "password": generate_password_hash("admin123"),
    "role": "admin",
}


class TestLogin(unittest.TestCase):
    def setUp(self):
        # Make the app, but skip creating real database tables
        with patch("app.models.database.Database.create_tables"):
            self.app = create_app()
        self.app.config["TESTING"] = True

        # The test client acts like a browser
        self.client = self.app.test_client()

        # Our forms need a CSRF token, so put one in the session
        with self.client.session_transaction() as sess:
            sess["csrf_token"] = "abc123"

    # Helper: send the login form
    def login(self, email, password):
        return self.client.post("/login", data={
            "email": email,
            "password": password,
            "csrf_token": "abc123",
        })

    # ── Test 1 ───────────────────────────────────────────
    def test_login_page_opens(self):
        response = self.client.get("/login")
        self.assertEqual(response.status_code, 200)

    # ── Test 2 ───────────────────────────────────────────
    def test_empty_email_and_password(self):
        response = self.login("", "")
        self.assertIn(b"Email and password are required.", response.data)

    # ── Test 3 ───────────────────────────────────────────
    def test_empty_password(self):
        response = self.login("user@test.com", "")
        self.assertIn(b"Email and password are required.", response.data)

    # ── Test 4 ───────────────────────────────────────────
    # patch.object replaces the database search with a fake one
    @patch.object(User, "find_by", return_value=None)
    def test_email_not_found(self, fake_find_by):
        response = self.login("nobody@test.com", "123456")
        self.assertIn(b"Invalid email or password.", response.data)

    # ── Test 5 ───────────────────────────────────────────
    @patch.object(User, "find_by", return_value=FAKE_USER)
    def test_wrong_password(self, fake_find_by):
        response = self.login("user@test.com", "wrongpass")
        self.assertIn(b"Invalid email or password.", response.data)

    # ── Test 6 ───────────────────────────────────────────
    @patch.object(User, "find_by", return_value=FAKE_USER)
    def test_user_login_success(self, fake_find_by):
        response = self.login("user@test.com", "user123")
        # 302 = redirect
        self.assertEqual(response.status_code, 302)
        self.assertIn("/dashboard", response.location)

    # ── Test 7 ───────────────────────────────────────────
    @patch.object(User, "find_by", return_value=FAKE_ADMIN)
    def test_admin_login_success(self, fake_find_by):
        response = self.login("admin@gmail.com", "admin123")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/dashboards", response.location)

    # ── Test 8 ───────────────────────────────────────────
    @patch.object(User, "find_by", return_value=FAKE_USER)
    def test_session_saved_after_login(self, fake_find_by):
        self.login("user@test.com", "user123")
        with self.client.session_transaction() as sess:
            self.assertEqual(sess["user_id"], 2)
            self.assertEqual(sess["role"], "user")

    # ── Test 9 ───────────────────────────────────────────
    def test_no_csrf_token_is_blocked(self):
        response = self.client.post("/login", data={
            "email": "user@test.com",
            "password": "user123",
        })
        # 403 = forbidden
        self.assertEqual(response.status_code, 403)

    # ── Test 10 ──────────────────────────────────────────
    def test_logout(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 2
        self.client.get("/logout")
        with self.client.session_transaction() as sess:
            self.assertNotIn("user_id", sess)

    # ── Test 11 ──────────────────────────────────────────
    def test_dashboard_needs_login(self):
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.location)


if __name__ == "__main__":
    unittest.main()
