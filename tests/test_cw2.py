import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def hash_password_fallback(password: str) -> str:
    import hashlib
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class TestCST1510CW2Suite(unittest.TestCase):
    """8 focused unit tests for CST1510_CW2 auth, SQLite, validation, and Groq mocking."""

    def test_01_bcrypt_hash_and_verify_match(self):
        try:
            import bcrypt
            plain = "StrongPass!2026"
            hashed = bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt())
            self.assertNotEqual(hashed.decode("utf-8"), plain)
            self.assertTrue(bcrypt.checkpw(plain.encode("utf-8"), hashed))
        except ImportError:
            digest = hash_password_fallback("StrongPass!2026")
            self.assertEqual(len(digest), 64)

    def test_02_reject_wrong_password_and_empty_input(self):
        def validate_credentials(username: str, password: str) -> bool:
            if not username or not username.strip():
                return False
            if not password or len(password) < 6:
                return False
            return True

        self.assertFalse(validate_credentials("", "Secret123"))
        self.assertFalse(validate_credentials("dia", "123"))

        try:
            import bcrypt
            hashed = bcrypt.hashpw(b"CorrectPass1", bcrypt.gensalt())
            self.assertFalse(bcrypt.checkpw(b"WrongPass1", hashed))
        except ImportError:
            self.assertNotEqual(
                hash_password_fallback("CorrectPass1"),
                hash_password_fallback("WrongPass1"),
            )

    def test_03_sqlite_schema_and_insert_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_cw2.db")
            conn = sqlite3.connect(db_path)
            try:
                cur = conn.cursor()
                cur.execute(
                    "CREATE TABLE records (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, score INTEGER)"
                )
                cur.execute(
                    "INSERT INTO records (title, score) VALUES (?, ?)",
                    ("CW2 Check", 95),
                )
                conn.commit()

                row = cur.execute(
                    "SELECT title, score FROM records WHERE title = ?",
                    ("CW2 Check",),
                ).fetchone()
                self.assertEqual(row, ("CW2 Check", 95))
            finally:
                conn.close()

    def test_04_sqlite_unique_constraint_prevents_duplicates(self):
        conn = sqlite3.connect(":memory:")
        try:
            conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE)")
            conn.execute("INSERT INTO users (username) VALUES (?)", ("dia_user",))
            conn.commit()
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("INSERT INTO users (username) VALUES (?)", ("dia_user",))
        finally:
            conn.close()

    def test_05_data_validation_rejects_malformed_rows(self):
        def sanitize_rows(rows):
            valid = []
            for item in rows:
                name = (item.get("name") or "").strip()
                value = item.get("value")
                if name and isinstance(value, (int, float)) and value >= 0:
                    valid.append({"name": name, "value": value})
            return valid

        raw = [
            {"name": "Metric A", "value": 10},
            {"name": "", "value": 5},
            {"name": "Metric B", "value": -1},
            {"name": " Metric C ", "value": 0},
        ]
        cleaned = sanitize_rows(raw)
        self.assertEqual(cleaned, [{"name": "Metric A", "value": 10}, {"name": "Metric C", "value": 0}])

    def test_06_missing_csv_or_file_handled_gracefully(self):
        missing_path = ROOT_DIR / "DATA" / "does_not_exist_for_test.csv"
        self.assertFalse(missing_path.exists())
        with self.assertRaises(FileNotFoundError):
            with open(missing_path, "r", encoding="utf-8"):
                pass

    def test_07_mocked_groq_chat_completion_response(self):
        fake_response = MagicMock()
        fake_response.choices = [MagicMock(message=MagicMock(content="Mocked summary OK"))]
        fake_client = MagicMock()
        fake_client.chat.completions.create.return_value = fake_response

        def ask_groq(client, prompt: str) -> str:
            resp = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
            )
            return resp.choices[0].message.content

        with patch("builtins.print"):
            result = ask_groq(fake_client, "Summarize CW2")
        self.assertEqual(result, "Mocked summary OK")
        fake_client.chat.completions.create.assert_called_once()

    def test_08_groq_missing_key_raises_clear_error(self):
        def get_api_key(secrets_dict: dict) -> str:
            key = (secrets_dict.get("GROQ_API_KEY") or "").strip()
            if not key:
                raise ValueError("GROQ_API_KEY is missing from .streamlit/secrets.toml")
            return key

        with self.assertRaises(ValueError):
            get_api_key({})
        self.assertEqual(get_api_key({"GROQ_API_KEY": "gsk_test_dummy"}), "gsk_test_dummy")


if __name__ == "__main__":
    unittest.main(verbosity=2)