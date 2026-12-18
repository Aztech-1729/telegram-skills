"""Offline regression tests for credential-safe Telegram diagnostics."""
import contextlib
import io
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import telegram_smoke


TOKEN = "123456:" + "x" * 30


class TelegramSmokeTests(unittest.TestCase):
    def invoke(self, token=TOKEN, error=None, body=b'{"ok":true,"result":{"id":1,"is_bot":true}}'):
        output = io.StringIO()
        with patch.dict(os.environ, {"TELEGRAM_TEST_BOT_TOKEN": token}, clear=True), patch.object(telegram_smoke, "build_opener") as factory, contextlib.redirect_stdout(output):
            opener = factory.return_value
            opener.open.side_effect = error
            opener.open.return_value.__enter__.return_value.read.return_value = body
            code = telegram_smoke.main()
            if not token or token == "invalid":
                factory.assert_not_called()
            else:
                opener.open.assert_called_once()
        self.assertNotIn(TOKEN, output.getvalue())
        self.assertNotIn("https://", output.getvalue())
        return code, output.getvalue()

    def test_http_errors(self):
        for status, reason in [(401, "authentication rejected"), (403, "authentication rejected"), (404, "endpoint or token invalid"), (429, "rate limited"), (503, "upstream service error"), (302, "redirect rejected"), (400, "unexpected HTTP error")]:
            with self.subTest(status=status):
                code, output = self.invoke(error=HTTPError("https://example.test/" + TOKEN, status, TOKEN, {}, None))
                self.assertEqual(code, 1)
                self.assertIn(reason, output)
                self.assertIn(f"HTTP {status}", output)

    def test_transport_errors(self):
        for error in (URLError(TOKEN), TimeoutError(TOKEN), OSError(TOKEN)):
            code, output = self.invoke(error=error)
            self.assertEqual(code, 1)
            self.assertIn("network or transport error", output)

    def test_invalid_responses(self):
        for body in (b"not json", b'{"ok":false}', b'{"ok":true,"result":{"id":true,"is_bot":true}}', b"x" * 65537, b"\xff"):
            code, output = self.invoke(body=body)
            self.assertEqual(code, 1)
            self.assertIn("response validation failed", output)

    def test_success_and_configuration(self):
        self.assertEqual(self.invoke()[0], 0)
        self.assertIn("PASSED", self.invoke()[1])
        self.assertEqual(self.invoke(token="")[0], 0)
        self.assertIn("SKIPPED", self.invoke(token="")[1])
        self.assertEqual(self.invoke(token="invalid")[0], 1)

    def test_redirect_handler_rejects_forwarding(self):
        self.assertIsNone(telegram_smoke.NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.test"))


if __name__ == "__main__":
    unittest.main()
