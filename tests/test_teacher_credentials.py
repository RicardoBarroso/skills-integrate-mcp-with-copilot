import importlib.util
import json
import os
from pathlib import Path
import secrets
import tempfile
import unittest
from unittest.mock import patch

from fastapi import HTTPException


APP_PATH = Path(__file__).resolve().parents[1] / "src" / "app.py"


def load_app(credentials_file):
    with patch.dict(os.environ, {"TEACHERS_FILE": str(credentials_file)}):
        spec = importlib.util.spec_from_file_location("activities_app", APP_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module


class TeacherCredentialsTests(unittest.TestCase):
    def test_missing_file_disables_login(self):
        with tempfile.TemporaryDirectory() as directory:
            app = load_app(Path(directory) / "missing.json")
            with self.assertRaises(HTTPException) as error:
                app.login(app.LoginRequest(**{"username": "admin", "password": "admin"}))
            self.assertEqual(error.exception.status_code, 401)
            self.assertEqual(app.teacher_credentials, [])
            with self.assertRaises(HTTPException) as error:
                app.signup_for_activity("Chess Club", "test@mergington.edu", None)
            self.assertEqual(error.exception.status_code, 401)

    def test_configured_credentials_allow_login_and_mutations(self):
        with tempfile.TemporaryDirectory() as directory:
            credentials_file = Path(directory) / "teachers.json"
            password = secrets.token_urlsafe(32)
            credentials_file.write_text(
                json.dumps({"teachers": [{"username": "teacher", "password": password}]}),
                encoding="utf-8",
            )
            app = load_app(credentials_file)
            with self.assertRaises(HTTPException):
                app.login(app.LoginRequest(**{"username": "admin", "password": "admin"}))
            with self.assertRaises(HTTPException):
                app.login(app.LoginRequest(**{"username": "teacher", "password": "incorrect"}))

            session = app.login(app.LoginRequest(**{"username": "teacher", "password": password}))
            email = "test@mergington.edu"
            app.signup_for_activity("Chess Club", email, session["token"])
            self.assertIn(email, app.activities["Chess Club"]["participants"])
            app.unregister_from_activity("Chess Club", email, session["token"])
            self.assertNotIn(email, app.activities["Chess Club"]["participants"])

    def test_signup_validates_email_and_preserves_legacy_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            app = load_app(Path(directory) / "missing.json")
            app.teacher_sessions["session"] = "teacher"
            participants = app.activities["Chess Club"]["participants"]
            invalid_emails = [
                "", "not-an-email", 'x" onmouseover="alert(1)@example.com',
                "a..b@example.com", "student@-example.com", "student@example.com\n",
                "a" * 65 + "@example.com", "student@" + "a" * 64 + ".com",
                "student@example.com" + "a" * 254,
            ]
            for email in invalid_emails:
                with self.subTest(email=email):
                    with self.assertRaises(HTTPException) as error:
                        app.signup_for_activity("Chess Club", email, "session")
                    self.assertEqual(error.exception.status_code, 422)
                    self.assertNotIn(email, participants)

            email = "student.name+club@example-school.edu"
            app.signup_for_activity("Chess Club", email, "session")
            self.assertIn(email, participants)

            legacy_email = 'x" onmouseover="alert(1)@example.com'
            participants.append(legacy_email)
            app.unregister_from_activity("Chess Club", legacy_email, "session")
            self.assertNotIn(legacy_email, participants)


if __name__ == "__main__":
    unittest.main()
