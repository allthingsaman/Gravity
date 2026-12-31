"""The owner's face for a thumbnail.

1. From an EditKaro project: EditKaro already measured his feelings while reading the video (read/face-hands.json).
   The strongest moments of each feeling become frames, the sharpest of a few around each moment.
2. From a folder of photos (the face bank, or any folder): a numbered sheet with what was measured on each.
Either way Claude looks at the sheet and chooses; nothing is chosen blind."""
import json
import shutil
import subprocess
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

from . import origin
from .pictures import faces as find_faces, read, sheet, write

PHOTOS = ('.jpg', '.jpeg', '.png', '.webp')


def frame(video, seconds, out=None):
    """One frame of a video at a time in seconds, as a picture."""
    img = None
    if shutil.which('ffmpeg'):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{seconds:.3f}', '-i', str(video), '-frames:v', '1',
                            '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
        if r.returncode == 0 and r.stdout:
            img = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        cap = cv2.VideoCapture(str(video))
        cap.set(cv2.CAP_PROP_POS_MSEC, seconds * 1000)
        ok, img = cap.read()
        cap.release()
        if not ok:
            raise SystemExit(f'Could not read a picture at {seconds:.1f} s from {video}')
    if out:
        write(out, img, 96)
    return img


def measure(img):
    """What code can say about a face photo: how big the face is, how sharp, and which way the head looks."""
    f = find_faces(img)
    if not f:
        return None
    p = f[0]['points']
    x, y, w, h = f[0]['box']
    eye_d = float(np.linalg.norm(p[1] - p[0]))
    turn = float((p[2][0] - (p[0][0] + p[1][0]) / 2) / max(eye_d, 1))         # the nose off the middle of the eyes
    crop = img[max(0, int(y)):int(y + h), max(0, int(x)):int(x + w)]
    sharp = float(cv2.Laplacian(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()) if crop.size else 0.0
    return {'face_height': round(h / img.shape[0], 2), 'eye_distance': round(eye_d), 'sharp': round(sharp),
            'looks': 'straight' if abs(turn) < 0.12 else ('to his left (our right)' if turn > 0 else 'to his right (our left)'),
            'box': [round(v) for v in (x, y, w, h)]}


def _find_video(project, name, raw=None):
    """The recording a reading was made from: a path in project.json that ends in its name, else under the raw folder."""
    pj = project / 'project.json'
    if pj.exists():
        for s in json.dumps(json.loads(pj.read_text(encoding='utf-8'))).split('"'):
            if s.replace('\\\\', '/').replace('\\', '/').endswith(name) and Path(s.replace('\\\\', '\\')).exists():
                return Path(s.replace('\\\\', '\\'))
    for base in [raw, project]:
        if base and Path(base).exists():
            hit = next(Path(base).rglob(name), None)
            if hit:
                return hit
    return None


def from_project(project, out, each=3, raw=None):
    project, out = Path(project), Path(out)
    f = project / 'read' / 'face-hands.json'
    if not f.exists():
        raise SystemExit(f'{project} has no reading of his face yet (read/face-hands.json). In EditKaro: python run.py read <project>')
    best = defaultdict(list)
    for pc in json.loads(f.read_text(encoding='utf-8'))['pieces']:
        name = pc['key'].split('|')[0]
        for s in pc['samples']:
            if s.get('ex') and s.get('face'):
                for k, v in s['ex'].items():
                    if k != 'neutral':
                        best[k].append((v, name, s['f']))
    videos, tiles, labels, picked_all = {}, [], [], []
    for feeling in sorted(best):
        picked = []
        for v, name, t in sorted(best[feeling], reverse=True):
            if any(abs(t - q) < 8 for q in picked):
                continue
            if name not in videos:
                videos[name] = _find_video(project, name, raw)
            if not videos[name]:
                continue
            shots = [(t + dt, frame(videos[name], max(0, t + dt))) for dt in (-0.12, 0, 0.12)]
            marks = [((measure(im) or {}).get('sharp', 0), tt, im) for tt, im in shots]
            sharp, tt, im = max(marks, key=lambda m: m[0])
            picked.append(t)
            p = out / f'{feeling}-{len(picked)}-{tt:.1f}s.png'
            write(p, im)
            origin.mark(p, **{'from': 'owner'})
            tiles.append(im)
            labels.append(f'{len(tiles)} {feeling} {v:.2f} at {tt:.1f}s')
            picked_all.append({'n': len(tiles), 'file': p.name, 'feeling': feeling, 'strength': round(v, 2),
                               'time': round(tt, 2), 'video': str(videos[name]), **(measure(im) or {})})
            if len(picked) == each:
                break
    if not tiles:
        raise SystemExit('No frames found: I could not find the recording. Give its folder with --raw.')
    write(out / 'faces.jpg', sheet(tiles, 3, labels=labels), 88)
    (out / 'faces.json').write_text(json.dumps(picked_all, indent=1), encoding='utf-8')
    print(f'{len(tiles)} frames in {out}. Look at faces.jpg and choose by number; faces.json has what was measured.')
    return picked_all


def from_folder(folder, out=None):
    folder = Path(folder)
    out = Path(out) if out else folder
    tiles, labels, rows = [], [], []
    for p in sorted(folder.iterdir()):
        if p.suffix.lower() not in PHOTOS or p.stem.endswith(('-cut', '-see')) or p.name == 'faces.jpg':
            continue
        img = read(p)
        m = measure(img)
        tiles.append(img)
        labels.append(f'{len(tiles)} {p.stem[:26]}')
        rows.append({'n': len(tiles), 'file': p.name, **(m or {'face': 'none found'})})
    if not tiles:
        raise SystemExit(f'No photos in {folder}')
    write(out / 'faces.jpg', sheet(tiles, 4, size=(480, 480) if tiles[0].shape[0] >= tiles[0].shape[1] else (640, 360), labels=labels), 88)
    (out / 'faces.json').write_text(json.dumps(rows, indent=1), encoding='utf-8')
    print(f'{len(tiles)} photos. Look at {out / "faces.jpg"} and choose by number; faces.json has what was measured.')
    return rows
