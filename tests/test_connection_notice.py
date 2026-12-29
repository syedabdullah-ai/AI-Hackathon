import os
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest


APP = str(Path(__file__).resolve().parents[1] / "app.py")


class ConnectionNoticeTests(unittest.TestCase):
    def run_connection(self, response):
        # A dummy value and mock prevent any actual network call or real key use.
        with patch.dict(os.environ, {"GROQ_API_KEY": "fake-ci-test-key"}), \
                patch("requests.post", return_value=response) as mock_post:
            app = AppTest.from_file(APP, default_timeout=45).run()
            self.assertFalse(app.exception)
            next(b for b in app.button if b.label == "Test AI Connection (no dataset sent)").click().run()
            self.assertFalse(app.exception)
            mock_post.assert_called_once()
            payload = mock_post.call_args.kwargs["json"]
            self.assertEqual(payload["messages"], [{"role": "user", "content": "Reply with exactly OK."}])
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
