"""Sets Gravity up: its own Python environment (.venv), the libraries, and four small models: the face finder
(230 KB), the face match ("is it the same person?", 39 MB), the expression model (which feeling is on a face, 16 MB) and the
hand finder (is it a hand that is blurred there?, 4 MB).
Run:  python install.py      (python3 on macOS and Linux). Safe to run again.
The big tools (the cut-out model, the sharpening program, the picture model) are yours to place: docs/installation.md."""
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
CACHE = Path(os.environ.get('GRAVITY_CACHE') or Path.home() / '.cache' / 'gravity')
FACE = 'face_detection_yunet_2023mar.onnx'
ZOO = 'https://github.com/opencv/opencv_zoo/raw/main/models/'
FEELINGS = ('https://raw.githubusercontent.com/sb-ai-lab/EmotiEffLib/af833487321c3efdcb1768a91a6c656a1986fdf6/'
            'models/affectnet_emotions/onnx/')
SMALL_MODELS = [(FACE, ZOO + 'face_detection_yunet/', 'the small face finder (230 KB)'),
                ('face_recognition_sface_2021dec.onnx', ZOO + 'face_recognition_sface/', 'the small face match (39 MB)'),
                ('enet_b0_8_best_vgaf.onnx', FEELINGS, 'the expression model (16 MB)'),
                ('palm_detection_mediapipe_2023feb.onnx', ZOO + 'palm_detection_mediapipe/', 'the hand finder (4 MB)')]

if not PY.exists():
    print('Making the Python environment (.venv) ...')
    subprocess.check_call([sys.executable, '-m', 'venv', str(ROOT / '.venv')])
print('Installing the libraries ...')
subprocess.check_call([str(PY), '-m', 'pip', 'install', '-q', '--upgrade', 'pip'])
subprocess.check_call([str(PY), '-m', 'pip', 'install', '-q', '-r', str(ROOT / 'requirements.txt')])
for name, folder, what in SMALL_MODELS:
    model = CACHE / 'models' / name
    if model.exists():
        continue
    model.parent.mkdir(parents=True, exist_ok=True)
    other = Path.home() / '.cache' / 'editkaro' / 'models' / name        # already on this computer? copy, don't download
    if other.exists():
        shutil.copy2(other, model)
    else:
        print(f'Downloading {what} ...')
        urllib.request.urlretrieve(folder + name, model)
local = ROOT / 'settings.local.json'
if not local.exists():
    local.write_text('{\n  "tools": {"cutout_model": "", "sharpen": "", "sharpen_card": 0, "picture_model": "",\n'
                     '            "face_mover": "", "quality_lift": ""},\n'
                     '  "keys_file": "",\n  "references": "",\n  "face_bank": ""\n}\n', encoding='utf-8')
    print('Made settings.local.json (private): put the paths of your tools there (docs/installation.md).')
print('Done. Try:  python run.py')
