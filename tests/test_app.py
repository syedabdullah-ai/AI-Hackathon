import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class WorkspaceSmokeTests(unittest.TestCase):
    def test_sample_and_clear(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=45).run()
        self.assertFalse(app.exception)
        self.assertFalse(app.session_state["loaded"])
        next(b for b in app.button if "Use Sample Data" in b.label).click().run()
        self.assertFalse(app.exception)
        self.assertTrue(app.session_state["loaded"])
        self.assertEqual(len(app.session_state["df"]), 8)
        self.assertFalse(app.session_state["allow_cloud_ai"])
        next(b for b in app.button if b.label == "Calculate locally").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["local_result"][1]["value"], 8)
        next(b for b in app.button if "Clear View" in b.label).click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.session_state["loaded"])
        self.assertIsNone(app.session_state["df"])


if __name__ == "__main__":
    unittest.main()
