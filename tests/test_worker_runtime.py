import tempfile
import time
import unittest
from pathlib import Path

from projects.worker_runtime import AlreadyRunning, job_time_limit, single_instance_lock


class WorkerRuntimeTests(unittest.TestCase):
    def test_second_worker_is_refused_until_first_releases(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'worker.lock'
            with single_instance_lock(path):
                with self.assertRaises(AlreadyRunning):
                    with single_instance_lock(path):
                        pass
            with single_instance_lock(path):
                pass

    def test_long_job_is_interrupted(self):
        started = time.monotonic()
        with self.assertRaises(TimeoutError):
            with job_time_limit(0.2):
                while time.monotonic() - started < 5:
                    pass
        self.assertLess(time.monotonic() - started, 2)

    def test_finished_job_is_not_interrupted_later(self):
        with job_time_limit(0.2):
            pass
        end = time.monotonic() + 0.5
        while time.monotonic() < end:
            pass
