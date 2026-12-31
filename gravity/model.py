"""The picture model on your own computer (settings "tools" -> "picture_model": a folder with bin/, cudart/ and
models/) and the sharpening program ("sharpen"). Both run on the graphics card; a 4 GB card is enough.

When to use it: only for what no real picture can give (a scene that does not exist: a place, smoke, fire, a room,
a prop, a body in a pose with a stand-in head). Never for a real person's or a film character's face: those are
always real pictures. The owner's own face is set over a stand-in by `headset`, never drawn."""
import os
import subprocess
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np

from . import config, origin
from .pictures import grow_shape, keep_real, read, write

MODELS = {
    # fast scenes from words, and the soft blending pass over a finished picture
    'scene': {'diffusion': 'z_image_turbo-Q3_K.gguf', 'vae': 'ae.safetensors',
              'llm': 'Qwen3-4B-Instruct-2507-Q4_K_M.gguf', 'steps': 8, 'extra': []},
    # changes or combines given pictures (up to two with -r); follows a layout better
    'edit': {'diffusion': 'flux-2-klein-4b-Q4_0.gguf', 'vae': 'flux2-vae.safetensors',
             'llm': 'Qwen3-4B-Q4_K_M.gguf', 'steps': 4, 'extra': ['--sampling-method', 'euler']},
}


def _run(args, log):
    base = config.tool('picture_model')
    exe = base / 'bin' / 'sd-cli.exe'
    if not exe.exists():
        exe = base / 'bin' / 'sd-cli'
    env = dict(os.environ)
    env['PATH'] = str(base / 'cudart') + os.pathsep + str(base / 'bin') + os.pathsep + env.get('PATH', '')
    t = time.time()
    with open(log, 'w', encoding='utf-8', errors='ignore') as f:
        r = subprocess.run([str(exe)] + [str(a) for a in args], stdout=f, stderr=subprocess.STDOUT, env=env)
    text = Path(log).read_text(encoding='utf-8', errors='ignore')
    if r.returncode != 0 or 'out of memory' in text.lower():
        tail = '\n'.join(text.strip().splitlines()[-6:])
        raise SystemExit(f'The picture model stopped. Its last lines:\n{tail}\n(the whole log: {log}). '
                         'If it ran out of memory: close other programs that use the graphics card, or make the picture smaller.')
    return time.time() - t


def draw(words, out, kind='scene', size=(1280, 720), seed=7, refs=(), start=None, strength=None):
    """words -> a picture. kind "scene" (from words) or "edit" (from words and one or two given pictures, `refs`).
    `start` + `strength`: change a given picture only a little (the blending pass: 0.25 keeps faces, 0.4 changes them)."""
    m = MODELS[kind]
    base = config.tool('picture_model') / 'models'
    for k in ('diffusion', 'vae', 'llm'):
        if not (base / m[k]).exists():
            raise SystemExit(f'The picture model\'s file {m[k]} is missing in {base} (docs/installation.md).')
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    args = ['--diffusion-model', base / m['diffusion'], '--vae', base / m['vae'], '--llm', base / m['llm']]
    for r in refs:
        args += ['-r', r]
    if start:
        args += ['-i', start, '--strength', strength if strength is not None else 0.25]
    args += ['-p', words, '--cfg-scale', '1.0', '--steps', m['steps']] + m['extra']
    args += ['-W', size[0], '-H', size[1], '--offload-to-cpu', '--vae-tiling', '-s', seed, '-o', out]
    if start and origin.of(start).get('face'):
        print(f'LOOK: a real head was set into {Path(start).name}. A soft pass redraws it (at strength 0.16 it was somebody else): no blend after '
              '`headset`, or set the true face back with --core.')
    secs = _run(args, out.with_suffix('.log'))
    out.with_suffix('.words.txt').write_text(words, encoding='utf-8')
    if start:
        origin.made(out, start, 'blend')
    else:
        origin.mark(out, **{'from': 'scene'})          # nobody real is in it
    print(f'{out}: drawn in {secs:.0f} s (seed {seed}). The words are kept in {out.with_suffix(".words.txt").name}.')
    return out


def sharpen(src, out, scale=4, real=None):
    """A small picture made 4 times bigger and sharp (a small still, a face from a video). A cut-out grows with its shape: cut first,
    enlarge after. `real` (settings "sharpen_real"): how much of the picture's own skin and grain stays; its own light always does."""
    real = float(config.settings().get('sharpen_real', 0.45) if real is None else real)
    both = read(src, cv2.IMREAD_UNCHANGED)
    cut, t = both.ndim == 3 and both.shape[2] == 4, time.time()
    if cut or real:
        small = both[..., :3] if both.ndim == 3 and both.dtype == np.uint8 else read(src)
        with tempfile.TemporaryDirectory(prefix='gravity-') as d:
            big = keep_real(small, read(_sharpen(write(Path(d) / 'in.png', small), Path(d) / 'out.png', scale)), real)
        write(out, np.dstack([big, grow_shape(both[..., 3], small, big)]) if cut else big)
    else:
        _sharpen(src, out, scale)
    print(f'{out}: {scale} times bigger and sharp in {time.time() - t:.0f} s' + (', the cut-out and its shape together' if cut else '')
          + (f', {real:.0%} of its own skin and grain kept (--real 0 = none)' if real else ''))
    origin.made(out, src, 'sharpen')
    return Path(out)


def _sharpen(src, out, scale):
    exe = config.tool('sharpen')
    card = (config.settings().get('tools') or {}).get('sharpen_card', 0)
    r = subprocess.run([str(exe), '-i', str(src), '-o', str(out), '-n', 'realesrgan-x4plus', '-s', str(scale),
                        '-g', str(card), '-t', '200'], cwd=str(Path(exe).parent), capture_output=True, text=True)
    if r.returncode != 0 or not Path(out).exists():
        raise SystemExit('The sharpening program stopped: ' + (r.stderr or '').strip()[-300:])
    return Path(out)
