import unittest
from unittest.mock import patch

from forge_core.services.joplin import JoplinClient


class JoplinTimeoutIssue745Tests(unittest.TestCase):
    @patch("forge_core.services.joplin.urllib.request.urlopen")
    def test_request_passes_finite_timeout(self, urlopen):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return b'{}'
        urlopen.return_value = Response()
        JoplinClient("token")._request("folders")
        self.assertEqual(urlopen.call_args.kwargs["timeout"], JoplinClient.REQUEST_TIMEOUT)
        self.assertGreater(JoplinClient.REQUEST_TIMEOUT, 0)


if __name__ == "__main__":
    unittest.main()
