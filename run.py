"""Gravity's single entry point. Always runs inside the project's .venv (made by install.py).
`python run.py` lists the commands (python3 on macOS and Linux)."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')

if __name__ == '__main__':
    if not PY.exists():
        sys.exit('Gravity is not installed yet. Run:  python install.py')
    if Path(sys.executable).resolve() != PY.resolve() and not os.environ.get('GRAVITY_INSIDE'):
        env = dict(os.environ, GRAVITY_INSIDE='1', PYTHONUTF8='1', PYTHONIOENCODING='utf-8',
                   OPENCV_LOG_LEVEL=os.environ.get('OPENCV_LOG_LEVEL', 'ERROR'))
        sys.exit(subprocess.run([str(PY), str(ROOT / 'run.py')] + sys.argv[1:], env=env).returncode)
    sys.path.insert(0, str(ROOT))
    from gravity.cli import main
    sys.exit(main())
