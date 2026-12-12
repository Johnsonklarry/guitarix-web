import json
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import backing  # noqa: E402


class BackingListingBoundsTests(unittest.TestCase):
    def test_listing_caps_probes_and_progresses_across_requests(self):
        with tempfile.TemporaryDirectory() as directory:
            for index in range(5):
                with open(os.path.join(directory, f"track{index}.wav"), "wb") as audio:
                    audio.write(b"fake audio")

            library = backing.Backing.__new__(backing.Backing)
            library.dir = directory
            library._durations = {}

            result = SimpleNamespace(
                stdout=json.dumps({"format": {"duration": "10.0"}}).encode("utf-8")
            )
            with patch("backing.shutil.which", return_value="/usr/bin/ffprobe"), patch(
                "backing.subprocess.run", return_value=result
            ) as run:
                first = library.listing()
                self.assertEqual(len(first), 5)
                self.assertLessEqual(run.call_count, 2)
                self.assertEqual(sum(item["duration"] is not None for item in first), 2)

                second = library.listing()
                self.assertEqual(run.call_count, 4)
                self.assertEqual(sum(item["duration"] is not None for item in second), 4)

                third = library.listing()
                self.assertEqual(run.call_count, 5)
                self.assertTrue(all(item["duration"] == 10.0 for item in third))


if __name__ == "__main__":
    unittest.main()
