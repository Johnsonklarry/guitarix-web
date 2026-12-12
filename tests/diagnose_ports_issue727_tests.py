import unittest

import diagnose


class DiagnosePortsIssue727Tests(unittest.TestCase):
    def test_missing_direction_suggests_full_matching_direction_ports(self):
        report = diagnose.Report()
        clients = {
            "other": {"output": ["other:capture_1"], "input": []},
            "system": {"output": [], "input": ["system:playback_1"]},
        }
        diagnose.check_jack(report, clients)
        fixes = " ".join(row[3] for row in report.rows)
        self.assertIn("other:capture_1", fixes)
        self.assertIn("system:playback_1", fixes)
        self.assertNotIn("other:playback", fixes)


if __name__ == "__main__":
    unittest.main()
