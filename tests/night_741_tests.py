import sys
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from forge_core import HEALTHY, UNAVAILABLE, Runner  # noqa: E402


class RunnerTimeoutTests(unittest.TestCase):
    def setUp(self):
        self.runner = Runner(timeout=0.02)

    def invoke_bounded(self, call, gate):
        outcome = {}

        def target():
            try:
                outcome["result"] = call()
            except BaseException as exc:
                outcome["error"] = exc

        worker = threading.Thread(target=target, daemon=True)
        worker.start()
        try:
            started_at = time.monotonic()
            worker.join(0.25)
            elapsed_before_release = time.monotonic() - started_at
            returned_before_release = not worker.is_alive()
        finally:
            gate.set()
            worker.join(0.25)

        self.assertFalse(worker.is_alive(), "Runner did not finish after the gate was released")
        if "error" in outcome:
            raise outcome["error"]
        return returned_before_release, outcome["result"], elapsed_before_release

    def test_reachability_times_out_when_transport_blocks(self):
        gate = threading.Event()

        def transport(timeout):
            gate.wait()
            return "ok"

        returned, result, elapsed = self.invoke_bounded(
            lambda: self.runner.reachability(transport), gate
        )
        self.assertTrue(returned, "reachability exceeded its timeout")
        self.assertLess(elapsed, 0.15)
        self.assertFalse(result.reachable)
        self.assertEqual(result.detail, "timed out")

    def test_run_times_out_when_transport_blocks(self):
        gate = threading.Event()

        def transport(timeout):
            gate.wait()
            return "ok"

        returned, result, elapsed = self.invoke_bounded(
            lambda: self.runner.run(transport, assess=lambda response: response == "ok"),
            gate,
        )
        self.assertTrue(returned, "run exceeded its timeout during transport")
        self.assertLess(elapsed, 0.15)
        self.assertEqual(result.status, UNAVAILABLE)
        self.assertEqual(result.detail, "timed out")
        self.assertFalse(result.reachable)
        self.assertFalse(result.functional)

    def test_run_times_out_when_assess_blocks(self):
        gate = threading.Event()

        def assess(response):
            gate.wait()
            return response == "ok"

        returned, result, elapsed = self.invoke_bounded(
            lambda: self.runner.run(lambda timeout: "ok", assess=assess), gate
        )
        self.assertTrue(returned, "run exceeded its timeout during assessment")
        self.assertLess(elapsed, 0.15)
        self.assertEqual(result.status, UNAVAILABLE)
        self.assertTrue(result.reachable)
        self.assertFalse(result.functional)

    def test_timely_transport_and_assess_are_healthy(self):
        gate = threading.Event()
        returned, result, _ = self.invoke_bounded(
            lambda: self.runner.run(
                lambda timeout: "ok", assess=lambda response: response == "ok"
            ),
            gate,
        )
        self.assertTrue(returned)
        self.assertEqual(result.status, HEALTHY)
        self.assertTrue(result.reachable)
        self.assertTrue(result.functional)

    def test_worker_capacity_exhaustion_fails_without_starting_transport(self):
        called = threading.Event()

        def transport(timeout):
            called.set()
            return "ok"

        with patch("forge_core._PROBE_WORKER_SLOTS", threading.BoundedSemaphore(0)):
            result = self.runner.reachability(transport)

        self.assertFalse(called.is_set())
        self.assertFalse(result.reachable)
        self.assertEqual(result.detail, "timed out")


if __name__ == "__main__":
    unittest.main()
