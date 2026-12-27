"""Portable exclusive state-file locks and atomic file access."""
import contextlib
import errno
import os
import time

if os.name == 'nt':
    import msvcrt
else:
    import fcntl


@contextlib.contextmanager
def locked(stream, nonblocking=False):
    if os.name == 'nt':
        fd = stream.fileno()
        while True:
            try:
                os.lseek(fd, 0, 0)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                break
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                    raise
                if nonblocking:
                    raise BlockingIOError(exc.errno, str(exc)) from exc
                time.sleep(0.05)
    else:
        fcntl.flock(stream, fcntl.LOCK_EX | (fcntl.LOCK_NB if nonblocking else 0))
    try:
        yield
    finally:
        if os.name == 'nt':
            os.lseek(fd, 0, 0)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        else:
            fcntl.flock(stream, fcntl.LOCK_UN)


def _retry(operation):
    deadline = time.monotonic() + 2
    while True:
        try:
            return operation()
        except PermissionError:
            if os.name != 'nt' or time.monotonic() >= deadline:
                raise
            time.sleep(0.05)


def replace(source, target):
    return _retry(lambda: os.replace(source, target))


def read_text(path):
    return _retry(lambda: path.read_text(encoding='utf-8'))
