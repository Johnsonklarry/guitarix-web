import io
import os
import sys
import unittest
import urllib.error
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from forge_core.services.spotify import (  # noqa: E402
    PremiumRequiredError,
    SpotifyClient,
    SpotifyError,
)


class SpotifyRequestBoundsTests(unittest.TestCase):
    def setUp(self):
        self.client = SpotifyClient(access_token="fake-token")

    @patch("forge_core.services.spotify.urllib.request.urlopen")
    def test_request_has_finite_timeout_and_wraps_transport_errors(self, urlopen):
        original = OSError("connection reset")
        urlopen.side_effect = original

        with self.assertRaises(SpotifyError) as raised:
            self.client.play()

        timeout = urlopen.call_args.kwargs.get("timeout")
        self.assertIsInstance(timeout, (int, float))
        self.assertGreater(timeout, 0)
        self.assertLess(timeout, float("inf"))
        self.assertIs(raised.exception.__cause__, original)

    @patch("forge_core.services.spotify.urllib.request.urlopen")
    def test_premium_required_http_error_is_preserved(self, urlopen):
        body = b'{"error":{"reason":"PREMIUM_REQUIRED"}}'
        urlopen.side_effect = urllib.error.HTTPError(
            "https://api.spotify.com/v1/me/player/play",
            403,
            "Forbidden",
            {},
            io.BytesIO(body),
        )

        with self.assertRaises(PremiumRequiredError):
            self.client.play()


if __name__ == "__main__":
    unittest.main()
