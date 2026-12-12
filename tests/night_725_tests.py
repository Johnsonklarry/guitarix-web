"""Regression tests for issue #725: warn when backing is excluded from a take."""
import atexit
import os
import sys
import tempfile
import unittest
from unittest import mock

# App construction creates its recording and backing directories. Keep them in
# a temporary home, and restore the caller's environment immediately afterward.
_old_home = os.environ.get("HOME")
_old_userprofile = os.environ.get("USERPROFILE")
_temp_home = tempfile.TemporaryDirectory(prefix="night725-home-")
os.environ["HOME"] = _temp_home.name
os.environ["USERPROFILE"] = _temp_home.name
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import app  # noqa: E402
finally:
    if _old_home is None:
        os.environ.pop("HOME", None)
    else:
        os.environ["HOME"] = _old_home
    if _old_userprofile is None:
        os.environ.pop("USERPROFILE", None)
    else:
        os.environ["USERPROFILE"] = _old_userprofile
atexit.register(_temp_home.cleanup)


class RecordStartBackingWarningTests(unittest.TestCase):
    def setUp(self):
        self.toast = self._patch(app, "toast")
        self.rec_start = self._patch(app.rec, "start", return_value={})
        self._patch(app, "socketio")  # Patch the module/object to allow emit
        self._patch(app, "_engine_parameters", return_value=None)
        self._patch(app, "rec_payload", return_value={})
        self.backing_status = self._patch(
            app.backing, "status", return_value={"playing": False, "include": True}
        )

    def _patch(self, target, attribute, **kwargs):
        patcher = mock.patch.object(target, attribute, **kwargs)
        patched = patcher.start()
        self.addCleanup(patcher.stop)
        return patched

    def _warnings(self):
        return [call for call in self.toast.call_args_list
                if len(call.args) > 1 and call.args[1] == "warning"]

    def test_warns_when_playing_and_excluded(self):
        self.backing_status.return_value = {"playing": True, "include": False}
        app.client_record_start({})
        self.assertEqual(len(self._warnings()), 1)
        self.rec_start.assert_called_once()

    def test_no_warning_when_stopped(self):
        self.backing_status.return_value = {"playing": False, "include": False}
        app.client_record_start({})
        self.assertEqual(self._warnings(), [])
        self.rec_start.assert_called_once()

    def test_no_warning_when_included(self):
        self.backing_status.return_value = {"playing": True, "include": True}
        app.client_record_start({})
        self.assertEqual(self._warnings(), [])
        self.rec_start.assert_called_once()

    def test_status_exception_does_not_prevent_rec_start(self):
        self.backing_status.side_effect = RuntimeError("status unavailable")
        app.client_record_start({})
        self.assertEqual(self._warnings(), [])
        self.rec_start.assert_called_once()


if __name__ == "__main__":
    unittest.main()
