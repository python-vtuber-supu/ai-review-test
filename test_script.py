import json
import os
import tempfile
import unittest
from unittest import mock

import script


class RegisterUserTest(unittest.TestCase):
    def test_saves_and_returns_message(self):
        old = os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            os.chdir(d)
            try:
                result = script.register_user(
                    {"name": "太郎", "email": "a@example.com"}
                )
                with open("users.jsonl", encoding="utf-8") as f:
                    rows = [json.loads(line) for line in f]
            finally:
                os.chdir(old)

        self.assertEqual(result, "登録が完了しました")
        self.assertEqual(rows, [{"name": "太郎", "email": "a@example.com"}])

    def test_missing_name_key(self):
        with mock.patch("script.save_to_file") as m:
            with self.assertRaises(KeyError):
                script.register_user({"email": "a@example.com"})
            m.assert_not_called()

    def test_missing_email_key(self):
        with mock.patch("script.save_to_file") as m:
            with self.assertRaises(KeyError):
                script.register_user({"name": "太郎"})
            m.assert_not_called()

    def test_save_failure_is_reraised(self):
        with mock.patch("script.save_to_file", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                script.register_user({"name": "太郎", "email": "a@example.com"})


class SaveToFileTest(unittest.TestCase):
    def test_appends_jsonl(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "users.jsonl")
            script.save_to_file({"name": "a", "email": "x"}, path)
            script.save_to_file({"name": "b", "email": "y"}, path)
            with open(path, encoding="utf-8") as f:
                rows = [json.loads(line) for line in f]
        self.assertEqual([r["name"] for r in rows], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
