"""The shelf: what a build needs again and again is kept in memory (a photo read from the disk, its speckles out, the faces in it, the picture up to a
layer). Only the page to finish by hand uses it (page.py): there the same recipe is built again after every change, and only from the changed layer up.
It never draws anything by itself: without a shelf the builder does every step anew, and the picture is the same, dot for dot."""
import threading
from collections import OrderedDict
from pathlib import Path

import numpy as np

ROOM = 500 * 2 ** 20             # bytes: the photos of a recipe and about thirty layers of a picture 1280 wide


def weight(v):
    """The bytes a kept thing holds (arrays inside lists and dicts too)."""
    if isinstance(v, np.ndarray):
        return v.nbytes
    if isinstance(v, dict):
        return sum(weight(x) for x in v.values())
    return sum(weight(x) for x in v) if isinstance(v, (list, tuple)) else 0


def stamp(path):
    """A file as it is now: another one under the same name is another thing."""
    s = Path(path).stat()
    return str(path), s.st_mtime_ns, s.st_size


class Shelf:
    def __init__(self, room=ROOM):
        self.room, self.held, self.things, self.lock = room, 0, OrderedDict(), threading.RLock()

    def get(self, key):
        with self.lock:
            if key not in self.things:
                return None
            self.things.move_to_end(key)
            return self.things[key][0]

    def put(self, key, thing, heavy=None):
        """`heavy`: its bytes, when parts of it are kept already."""
        with self.lock:
            self.held -= self.things.pop(key, (None, 0))[1]
            self.things[key] = (thing, weight(thing) if heavy is None else heavy)
            self.held += self.things[key][1]
            while self.held > self.room and len(self.things) > 1:        # what was not used for the longest time goes first
                self.held -= self.things.popitem(last=False)[1][1]
        return thing

    def keep(self, key, make):
        """The kept thing, or made now and kept. Whoever gets it must not change it."""
        hit = self.get(key)
        return hit if hit is not None else self.put(key, make())

    def clear(self):
        with self.lock:
            self.things.clear()
            self.held = 0
