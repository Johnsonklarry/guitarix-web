"""Regression tests for issue #725: warn when audible backing is left out of a take."""
import unittest
from unittest.mock import patch

import app


class BackingRecordWarningTests(unittest.TestCase):
    def run_record_start(self, backing_status, error=None):
        with patch.object(app, "_engine_parameters", return_value=None), \
                patch.object(app.rec, "start", return_value={"error": error}) as start, \
                patch.object(app.rec, "status", return_value={}), \
                patch.object(app, "reamp"), patch.object(app, "_export_job"), \
                patch.object(app, "BROADCAST", False), \
                patch.object(app, "backing") as backing, \
                patch.object(app, "toast") as toast, \
                patch.object(app.socketio, "emit") as emit, \
                patch.object(app.socketio, "start_background_task") as background:
            backing.include_in_takes = backing_status.get("include", False)
            backing.player.playing = backing_status.get("playing", False)
            backing.status.return_value = backing_status
            app.client_record_start()

        start.assert_called_once_with(None, dry=False, sidecar=None)
        backing.status.assert_called_once_with()
        emit.assert_called_once()
        self.assertEqual(emit.call_args.args[0], "rec")
        self.assertEqual(emit.call_args.args[1]["backing"], backing_status)
        return toast, background, backing.recording_started

    def test_start_error_takes_priority(self):
        toast, background, _ = self.run_record_start(
            {"playing": True, "kind": "backing", "include": False}, error="Busy")
        toast.assert_called_once_with("Busy", "error")
        background.assert_not_called()

    def test_warns_and_continues_when_excluded_backing_is_playing(self):
        toast, background, _ = self.run_record_start(
            {"playing": True, "kind": "backing", "include": False})

        toast.assert_called_once_with(
            "Warning: This backing track is playing but won't be in the take. "
            "Turn on Include in takes to record it.", "warn")
        background.assert_not_called()

    def test_does_not_warn_when_backing_is_included(self):
        toast, background, _ = self.run_record_start(
            {"playing": True, "kind": "backing", "include": True})

        toast.assert_not_called()
        background.assert_called_once()

    def test_does_not_warn_for_take_paused_idle_or_unknown_backing(self):
        for state in (
                {},
                {"playing": True, "kind": "backing"},
                {"playing": True, "kind": "backing", "paused": True, "include": False},
                {"playing": True, "kind": "take", "include": False},
                {"playing": False, "kind": None, "include": False}):
            with self.subTest(state=state):
                toast, background, _ = self.run_record_start(state)
                toast.assert_not_called()
                background.assert_not_called()


if __name__ == "__main__":
    unittest.main()
