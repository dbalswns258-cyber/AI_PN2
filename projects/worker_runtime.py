"""Operating-system differences for the single worker: instance lock and job time limit.

Linux keeps flock + an alarm signal. Windows has neither, so it uses a byte-range
lock and a timer thread that raises the timeout inside the worker thread.
"""
import ctypes
import os
import signal
import threading
from contextlib import contextmanager

if os.name == 'nt':
    import msvcrt
else:
    import fcntl


JOB_SECONDS = 120


class JobTimeout(TimeoutError):
    def __init__(self):
        super().__init__(f'작업 제한 시간 {JOB_SECONDS}초를 초과했습니다. 더 작은 구간으로 나누어 등록하세요.')


class AlreadyRunning(RuntimeError):
    pass


@contextmanager
def single_instance_lock(path):
    with open(path, 'a') as lock:
        try:
            if os.name == 'nt':
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise AlreadyRunning(str(path)) from exc
        try:
            yield
        finally:
            if os.name == 'nt':
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


@contextmanager
def job_time_limit(seconds):
    """Raise JobTimeout in the calling (main) thread when the block runs too long."""
    if os.name != 'nt':
        def expired(signum, frame):
            raise JobTimeout()
        previous = signal.signal(signal.SIGALRM, expired)
        signal.setitimer(signal.ITIMER_REAL, seconds)
        try:
            yield
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous)
        return

    # Delivered between Python instructions; a single long C call finishes first.
    thread_id = ctypes.c_ulong(threading.get_ident())
    guard = threading.Lock()
    finished = False

    def expire():
        with guard:
            if not finished:
                ctypes.pythonapi.PyThreadState_SetAsyncExc(thread_id, ctypes.py_object(JobTimeout))

    timer = threading.Timer(seconds, expire)
    timer.daemon = True
    timer.start()
    try:
        yield
    finally:
        with guard:
            finished = True
        timer.cancel()
