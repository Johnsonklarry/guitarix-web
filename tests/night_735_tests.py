import io
import json
import os
import sys
import unittest
import urllib.error
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from forge_core.services.node_red import NodeRedClient  # noqa: E402


class FakeResponse:
    def __init__(self, status, body=b""):
        self.status = status
        self.body = body

    def getcode(self):
        return self.status

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return None


class NodeRedHttpIntegrationTests(unittest.TestCase):
    @patch("forge_core.services.http.urllib.request.urlopen")
    def test_connectivity_and_flows_use_service_client_contract(self, urlopen):
        urlopen.side_effect = [
            FakeResponse(200),
            FakeResponse(200, json.dumps({"flows": [{"id": "flow-1"}]}).encode()),
        ]

        client = NodeRedClient("http://localhost:1880", "fake-token", timeout=15.0)

        self.assertTrue(client.check_connectivity())
        self.assertEqual(client.get_flows(), {"flows": [{"id": "flow-1"}]})

        connectivity_request = urlopen.call_args_list[0].args[0]
        flows_request = urlopen.call_args_list[1].args[0]
        self.assertEqual(connectivity_request.full_url, "http://localhost:1880/settings")
        self.assertEqual(flows_request.full_url, "http://localhost:1880/flows")
        self.assertEqual(flows_request.get_header("Authorization"), "Bearer fake-token")
        self.assertEqual(urlopen.call_args_list[0].kwargs["timeout"], 15.0)
        self.assertEqual(urlopen.call_args_list[1].kwargs["timeout"], 15.0)

    @patch("forge_core.services.http.urllib.request.urlopen")
    def test_flow_http_error_is_reported(self, urlopen):
        urlopen.side_effect = urllib.error.HTTPError(
            "http://localhost:1880/flows",
            500,
            "Internal Server Error",
            {},
            io.BytesIO(b""),
        )
        client = NodeRedClient("http://localhost:1880")

        with self.assertRaisesRegex(RuntimeError, "HTTP 500"):
            client.get_flows()


if __name__ == "__main__":
    unittest.main()
