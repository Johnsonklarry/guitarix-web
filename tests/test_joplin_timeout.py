import unittest
from unittest.mock import patch, MagicMock
from forge_core.services.joplin import JoplinClient

class TestJoplinTimeout(unittest.TestCase):
    @patch("urllib.request.urlopen")
    def test_request_timeout(self, mock_urlopen):
        # Setup
        client = JoplinClient(token="fake_token")
        mock_response = MagicMock()
        mock_response.read.return_value = b'{"items": []}'
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response

        # Execute
        client._request("folders")

        # Verify
        mock_urlopen.assert_called_once()
        args, kwargs = mock_urlopen.call_args
        self.assertEqual(kwargs.get("timeout"), 10)

if __name__ == "__main__":
    unittest.main()
