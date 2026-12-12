import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import diagnose  # noqa: E402


class JackPortDiagnosticTests(unittest.TestCase):
    def test_amp_output_lists_exact_ports_and_actionable_setting(self):
        clients = {
            "alt_amp": {
                "output": ["alt_amp:out_1", "alt_amp:out_2"],
                "input": [],
            },
            "input_client": {
                "output": [],
                "input": ["input_client:in_1"],
            },
        }
        report = diagnose.Report()

        diagnose.check_jack(report, clients)

        row = next(row for row in report.rows if row[1] == "jack: amp output")
        self.assertIn("alt_amp:out_1", row[2])
        self.assertIn("alt_amp:out_2", row[2])
        self.assertNotIn("input_client:in_1", row[2])
        self.assertIn('SOURCE_CLIENT = "alt_amp"', row[3])
        self.assertIn("recorder.py", row[3])


if __name__ == "__main__":
    unittest.main()
