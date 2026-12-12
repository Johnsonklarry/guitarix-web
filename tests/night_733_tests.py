import io
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from forge_core.services.TrueNAS import TrueNASError, read_ups_vars  # noqa: E402


class NutUpsTokenTests(unittest.TestCase):
    @patch("forge_core.services.TrueNAS.socket.create_connection")
    def test_valid_token_is_sent_and_response_is_parsed(self, connect):
        sock = MagicMock()
        sock.makefile.return_value = io.StringIO(
            'VAR rack-ups battery.charge "100"\nEND LIST VAR rack-ups\n'
        )
        connect.return_value.__enter__.return_value = sock

        values = read_ups_vars("localhost", "rack-ups")

        connect.assert_called_once_with(("localhost", 3493), timeout=10.0)
        sock.sendall.assert_called_once_with(b"LIST VAR rack-ups\n")
        self.assertEqual(values, {"battery.charge": "100"})

    @patch("forge_core.services.TrueNAS.socket.create_connection")
    def test_rejects_invalid_tokens_before_connecting(self, connect):
        for ups in (
            "",
            "two tokens",
            "rack-ups\nUSERNAME bad\n",
            "rack-ups\r",
            'rack"ups',
        ):
            with self.subTest(ups=ups):
                with self.assertRaises(TrueNASError):
                    read_ups_vars("localhost", ups)
        connect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
