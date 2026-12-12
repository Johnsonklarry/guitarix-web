"""Regression tests for issue #726: per-control touch step overrides."""
import unittest

import controls


class WidgetStepOverrideTests(unittest.TestCase):
    def build(self, widgets, parameters):
        spec = [{"prefix": "tone.", "title": "Tone", "widgets": widgets}]
        return controls.build_groups(spec, parameters)[0]["controls"]

    def test_matching_override_is_emitted_and_unmatched_control_keeps_engine_step(self):
        controls_out = self.build(
            [{"match": r"\.bass$", "step": 2.0}],
            {
                "tone.bass": {"id": "tone.bass", "name": "Bass", "min": 0, "max": 100, "step": 0.5},
                "tone.treble": {"id": "tone.treble", "name": "Treble", "min": 0, "max": 100, "step": 0.25},
            },
        )

        by_id = {control["id"]: control for control in controls_out}
        self.assertEqual(by_id["tone.bass"]["step"], 2.0)
        self.assertEqual(by_id["tone.treble"]["step"], 0.25)
        self.assertEqual(by_id["tone.bass"]["kind"], "slider")

    def test_step_only_metadata_keeps_inferred_widget_kind(self):
        controls_out = self.build(
            [{"match": r"\.bass$", "step": 2.0}],
            {"tone.bass": {"id": "tone.bass", "name": "Bass", "min": -10, "max": 10, "step": 0.5}},
        )

        self.assertEqual(controls_out[0]["kind"], "slider")
        self.assertEqual(controls_out[0]["step"], 2.0)

    def test_nonpositive_or_non_numeric_override_is_ignored(self):
        for value in (0, -1, True, "2"):
            with self.subTest(value=value):
                controls_out = self.build(
                    [{"match": r"\.bass$", "step": value}],
                    {"tone.bass": {"id": "tone.bass", "name": "Bass", "min": -10, "max": 10, "step": 0.5}},
                )
                self.assertEqual(controls_out[0]["step"], 0.5)


if __name__ == "__main__":
    unittest.main()
