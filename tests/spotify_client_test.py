import unittest
from unittest.mock import patch, MagicMock
import urllib.error
from forge_core.services.spotify import SpotifyClient, SpotifyError, PremiumRequiredError

class SpotifyClientTest(unittest.TestCase):
    def setUp(self):
        self.client = SpotifyClient(access_token="fake-token")

    @patch("urllib.request.urlopen")
    def test_timeout_raises_spotify_error(self, mock_urlopen):
        mock_urlopen.side_effect = TimeoutError("timed out")
        with self.assertRaises(SpotifyError) as cm:
            self.client.play()
        self.assertIn("Spotify connection error", str(cm.exception))

    @patch("urllib.request.urlopen")
    def test_play_calls_urlopen_with_timeout(self, mock_urlopen):
        mock_response = MagicMock()
        mock_urlopen.return_value = mock_response
        self.client.play()
        mock_urlopen.assert_called_once_with(
            unittest.mock.ANY,
            timeout=10
        )

    @patch("urllib.request.urlopen")
    def test_url_error_raises_spotify_error(self, mock_urlopen):
        mock_urlopen.side_effect = urllib.error.URLError("connection refused")
        with self.assertRaises(SpotifyError) as cm:
            self.client.play()
        self.assertIn("Spotify connection error", str(cm.exception))

    @patch("urllib.request.urlopen")
    def test_http_error_preserves_behavior(self, mock_urlopen):
        # Simulate 403 Premium Required
        mock_response = MagicMock()
        mock_response.read.return_value = b'{"error": {"reason": "PREMIUM_REQUIRED"}}'
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="http://api.spotify.com",
            code=403,
            msg="Forbidden",
            hdrs={},
            fp=mock_response
        )
        with self.assertRaises(PremiumRequiredError):
            self.client.play()

    @patch("urllib.request.urlopen")
    def test_http_error_500_raises_spotify_error(self, mock_urlopen):
        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="http://api.spotify.com",
            code=500,
            msg="Internal Server Error",
            hdrs={},
            fp=None
        )
        with self.assertRaises(SpotifyError) as cm:
            self.client.play()
        self.assertIn("500", str(cm.exception))

if __name__ == "__main__":
    unittest.main()
