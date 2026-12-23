"""Sets ThumbKaro up: its own Python environment (.venv), the libraries, and the small face finder (230 KB).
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
CACHE = Path(os.environ.get('THUMBKARO_CACHE') or Path.home() / '.cache' / 'thumbkaro')
FACE = 'face_detection_yunet_2023mar.onnx'
FACE_URL = 'https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/' + FACE

if not PY.exists():
    print('Making the Python environment (.venv) ...')
    subprocess.check_call([sys.executable, '-m', 'venv', str(ROOT / '.venv')])
print('Installing the libraries ...')
subprocess.check_call([str(PY), '-m', 'pip', 'install', '-q', '--upgrade', 'pip'])
subprocess.check_call([str(PY), '-m', 'pip', 'install', '-q', '-r', str(ROOT / 'requirements.txt')])
model = CACHE / 'models' / FACE
if not model.exists():
    model.parent.mkdir(parents=True, exist_ok=True)
    other = Path.home() / '.cache' / 'editkaro' / 'models' / FACE        # already on this computer? copy, don't download
    if other.exists():
        shutil.copy2(other, model)
    else:
        print('Downloading the small face finder (230 KB) ...')
        urllib.request.urlretrieve(FACE_URL, model)
local = ROOT / 'settings.local.json'
if not local.exists():
    local.write_text('{\n  "tools": {"cutout_model": "", "sharpen": "", "sharpen_card": 0, "picture_model": ""},\n'
                     '  "keys_file": "",\n  "references": "",\n  "face_bank": ""\n}\n', encoding='utf-8')
    print('Made settings.local.json (private): put the paths of your tools there (docs/installation.md).')
print('Done. Try:  python run.py')
