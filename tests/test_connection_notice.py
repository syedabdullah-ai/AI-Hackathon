import os
import requests
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest


APP = str(Path(__file__).resolve().parents[1] / "app.py")


class ConnectionNoticeTests(unittest.TestCase):
    def run_connection(self, response=None, *, exception=None):
        # A dummy value and mock prevent any actual network call or real key use.
        with patch.dict(os.environ, {"GROQ_API_KEY": "fake-ci-test-key"}), \
                patch("requests.post", return_value=response, side_effect=exception) as mock_post:
            app = AppTest.from_file(APP, default_timeout=45).run()
            self.assertFalse(app.exception)
            next(b for b in app.button if b.label == "Test AI Connection (no dataset sent)").click().run()
            self.assertFalse(app.exception)
            mock_post.assert_called_once()
            payload = mock_post.call_args.kwargs["json"]
            self.assertEqual(payload["messages"], [{"role": "user", "content": "Reply with exactly OK."}])
            self.assertGreaterEqual(payload["max_tokens"], 128)
            notice = next(m.value for m in app.markdown if m.value.startswith('<div class="groq-connection-notice"'))
            css = next(m.value for m in app.markdown if '.groq-connection-notice[data-state="success"]' in m.value)
            return notice, css

    def test_success_is_green_status(self):
        response = Mock(ok=True)
        response.json.return_value = {"choices": [{"message": {"content": "OK"}}]}
        notice, css = self.run_connection(response)
        self.assertIn('data-state="success" role="status"', notice)
        self.assertIn("AI connected successfully.", notice)
        self.assertNotIn('data-state="error"', notice)
        self.assertIn('background-color: #103d29;', css)
        self.assertIn('border-color: #37c77c;', css)

    def test_empty_valid_completion_is_green_but_discloses_no_answer(self):
        for text in ("", "   \n\t"):
            with self.subTest(text=text):
                response = Mock(ok=True, status_code=200)
                response.json.return_value = {"choices": [{"message": {"content": text}}]}
                notice, _ = self.run_connection(response)
                self.assertIn('data-state="success" role="status"', notice)
                self.assertIn("Groq accepted the test request but returned no visible answer text.", notice)
                self.assertNotIn("Connection failed", notice)

    def test_malformed_completion_is_red_not_success(self):
        for payload in ({}, {"choices": []}, {"choices": [{"message": {}}]},
                        {"choices": [{"message": {"content": None}}]},
                        {"choices": [{"message": {"content": 42}}]}):
            with self.subTest(payload=payload):
                response = Mock(ok=True, status_code=200)
                response.json.return_value = payload
                notice, _ = self.run_connection(response)
                self.assertIn('data-state="error" role="alert"', notice)
                self.assertIn("Groq returned an invalid response.", notice)
                self.assertNotIn("AI connected successfully.", notice)

    def test_invalid_json_is_red(self):
        response = Mock(ok=True, status_code=200)
        response.json.side_effect = ValueError("private raw JSON")
        notice, _ = self.run_connection(response)
        self.assertIn('data-state="error" role="alert"', notice)
        self.assertIn("Groq returned an invalid response.", notice)
        self.assertNotIn("private raw JSON", notice)

    def test_network_error_is_red(self):
        notice, _ = self.run_connection(exception=requests.exceptions.ConnectionError("private endpoint data"))
        self.assertIn('data-state="error" role="alert"', notice)
        self.assertIn("Could not reach Groq.", notice)
        self.assertNotIn("AI connected successfully.", notice)
        self.assertNotIn("private endpoint data", notice)

    def test_rate_limit_is_red(self):
        response = Mock(ok=False, status_code=429, text="private quota detail")
        notice, _ = self.run_connection(response)
        self.assertIn('data-state="error" role="alert"', notice)
        self.assertIn("HTTP 429", notice)
        self.assertNotIn("private quota detail", notice)

    def test_failure_is_red_alert_without_raw_response(self):
        response = Mock(ok=False, status_code=401, text="private fake failure")
        response.json.return_value = {"error": {"message": "private fake failure"}}
        notice, css = self.run_connection(response)
        self.assertIn('data-state="error" role="alert"', notice)
        self.assertIn("HTTP 401", notice)
        self.assertNotIn("private fake failure", notice)
        self.assertNotIn('data-state="success"', notice)
        self.assertIn('background-color: #481f2a;', css)
        self.assertIn('border-color: #f87171;', css)


if __name__ == "__main__":
    unittest.main()
