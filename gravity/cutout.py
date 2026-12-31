"""Cut a subject out of a picture (sharp edges, any subject: a person, a prop, a character) with the cut-out model
named in settings "tools" -> "cutout_model". It runs on the processor (the model is too big for a 4 GB graphics
card): about a minute a picture."""
import time
from pathlib import Path

import cv2
import numpy as np

from . import config, origin
from .pictures import read, write

_sess = None


def _session():
    global _sess
    if _sess is None:
        import onnxruntime as ort
        _sess = ort.InferenceSession(str(config.tool('cutout_model')), providers=['CPUExecutionProvider'])
    return _sess


def cut(src, dst=None):
    """Saves <name>-cut.png (the subject, the rest see-through) and <name>-cut-see.jpg (on pink, to check the edges)."""
    src = Path(src)
    dst = Path(dst) if dst else src.with_name(src.stem + '-cut.png')
    img = read(src)
    t = time.time()
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (1024, 1024), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    s = _session()
    out = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[-1]
    m = 1.0 / (1.0 + np.exp(-out[0, 0].astype(np.float32)))
    m = (m - m.min()) / max(1e-6, float(m.max() - m.min()))
    m = cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LANCZOS4).clip(0, 1)
    write(dst, np.dstack([img, (m * 255).astype(np.uint8)]))
    origin.made(dst, src, 'cut')
    pink = np.zeros_like(img) + np.array([200, 0, 255], np.uint8)
    see = (img * m[..., None] + pink * (1 - m[..., None])).astype(np.uint8)
    k = 1000 / max(see.shape[:2])
    write(dst.with_name(dst.stem + '-see.jpg'), cv2.resize(see, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), 88)
    print(f'{dst}: cut out in {time.time() - t:.0f} s. Look at {dst.stem}-see.jpg: are the hair and the edges right?')
    return dst
