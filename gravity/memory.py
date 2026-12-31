"""One big model at a time, on the whole computer, and never when the memory is gone.

31 Dec 2026: two cut-outs at once asked for 18 GB each on a computer with 15, and every other program got "memory allocation failed". One look
now needs 7 GB (cutout._session: it gives back what it no longer needs), and a second program waits here until the first one is done."""
import os
import sys
import tempfile
import time
from pathlib import Path

LOCK = Path(tempfile.gettempdir()) / 'gravity-big-model.lock'
_held = {}


def free():
    """(GB of real memory free, GB a program may still ask for). (None, None) where nobody can say."""
    if sys.platform == 'win32':
        import ctypes

        class Status(ctypes.Structure):
            _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong)] + \
                [(n, ctypes.c_ulonglong) for n in ('total', 'free', 'total_page', 'free_page', 'total_virtual', 'free_virtual', 'extended')]
        s = Status()
        s.length = ctypes.sizeof(s)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)):
            return s.free / 2 ** 30, s.free_page / 2 ** 30
    try:
        rows = dict(line.split(':') for line in Path('/proc/meminfo').read_text().splitlines())
        gb = {k: int(rows[k].split()[0]) / 2 ** 20 for k in ('MemAvailable', 'SwapFree')}
        return gb['MemAvailable'], gb['MemAvailable'] + gb['SwapFree']
    except (OSError, KeyError, ValueError):
        return None, None


def _take(path):
    """The lock, or None when another program has it. It goes by itself when the program ends, however it ends."""
    f = open(path, 'a+')
    try:
        if sys.platform == 'win32':
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except OSError:
        f.close()
        return None


def alone(need, what, wait_s=1200, say=print, sleep=time.sleep):
    """Waits until no other Gravity program has a big model and `need` GB can be had, then keeps the place until the program ends."""
    told, t = set(), time.time()
    while True:
        why = ''
        if os.getpid() not in _held:
            f = _take(LOCK)
            if f:
                _held.clear()
                _held[os.getpid()] = f
            else:
                why = 'another Gravity program has a big model open'
        real, may = free()
        if not why and real is not None and (real < 3 or may < need + 1):
            why = f'only {real:.1f} GB of memory are free, {what} needs about {need:.0f}'
        if not why:
            return
        if time.time() - t > wait_s:
            raise SystemExit(f'{what} did not start: {why}. Close what you do not need (a browser, a video program) and run it again.')
        if why.split(',')[0][:12] not in told:
            told.add(why.split(',')[0][:12])
            say(f'Waiting: {why}.')
        sleep(5)
