import json
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from forge_core.services.joplin import JoplinClient


class JoplinTimeoutTests(unittest.TestCase):
    @patch("forge_core.services.joplin.urllib.request.urlopen")
    def test_request_uses_finite_timeout(self, urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({}).encode("utf-8")
        response.__enter__.return_value = response
        urlopen.return_value = response

        result = JoplinClient("fake-token")._request("folders")

        self.assertEqual(result, {})
        self.assertEqual(urlopen.call_count, 1)
        timeout = urlopen.call_args.kwargs.get("timeout")
        self.assertIsInstance(timeout, (int, float))
        self.assertGreater(timeout, 0)
        self.assertLess(timeout, float("inf"))


if __name__ == "__main__":
    unittest.main()
