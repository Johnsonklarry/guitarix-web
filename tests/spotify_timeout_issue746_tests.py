import socket
import unittest
from unittest.mock import patch

from forge_core.services.spotify import SpotifyClient, SpotifyError


class SpotifyTimeoutIssue746Tests(unittest.TestCase):
    @patch("forge_core.services.spotify.urllib.request.urlopen", side_effect=TimeoutError("slow"))
    def test_timeout_uses_finite_deadline_and_maps_error(self, urlopen):
        client = SpotifyClient("token")
        with self.assertRaises(SpotifyError):
            client.pause()
        self.assertEqual(urlopen.call_args.kwargs["timeout"], SpotifyClient.REQUEST_TIMEOUT)

    @patch("forge_core.services.spotify.urllib.request.urlopen", side_effect=socket.timeout("slow"))
    def test_socket_timeout_maps_to_spotify_error(self, urlopen):
        with self.assertRaises(SpotifyError):
            SpotifyClient("token").pause()


if __name__ == "__main__":
    unittest.main()
