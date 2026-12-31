"""An old or small picture made better without becoming another picture: "you could amplify the image, but don't change the
character" (the owner, 31 Dec 2026).

A restoring model (Kandinsky ImageSR 2.0 Flash, MIT, run by stable-diffusion.cpp, MIT) makes it 2 or 4 times bigger; of its result
only the FINE detail is kept (pores, hair, cloth) and laid over the original's own shapes, so nothing moves and no face is
redrawn. Then the number: a face that is no longer the same person is thrown away.

For a game character's head before it is set into a scene, and for a drawn scene before the heads go in (so the join comes last,
at full size). Not for real people: an actor's still and the owner's photo stay as they are (`sharpen` enlarges them)."""
import os
import subprocess
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np

from . import alike, config, gamefaces, origin
from .pictures import grow_shape, read, write

MODEL = 'Kandinsky-ImageSR-2.0-Flash-INT8-ConvRot.safetensors'
MOST = 2560 * 1664          # dots of the result that a 4 GB card has been seen to manage (2048 x 2048)
FREEDOM = 2                 # 0 to 8, how much the model may invent
FALLS = 0.05                # more than this off the number to the person's other real pictures = not the same person any more
LOOK = 0.02                 # from here on: look twice (the ruler itself wobbles by that much)


def fine_only(small, better, times):
    """The better picture's fine detail over the small one's own shapes, colours and light."""
    H, W = better.shape[:2]
    big = cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    better = better.astype(np.float32)
    s = float(times)
    return np.clip(cv2.GaussianBlur(big, (0, 0), s) + better - cv2.GaussianBlur(better, (0, 0), s), 0, 255).astype(np.uint8)


def run(src, times, log):
    """The model itself: a picture in, `times` as big out."""
    base = config.tool('quality_lift')
    exe = next((base / 'bin' / n for n in ('sd-cli.exe', 'sd-cli') if (base / 'bin' / n).exists()), None)
    pm = Path((config.settings().get('tools') or {}).get('picture_model') or base)
    vae = next((p for p in (base / 'models' / 'ae.safetensors', pm / 'models' / 'ae.safetensors') if p.exists()), None)
    if not exe or not (base / 'models' / MODEL).exists() or not vae:
        raise SystemExit(f'The quality lift in {base} is not complete: it needs bin/sd-cli, models/{MODEL} and ae.safetensors '
                         '(docs/installation.md).')
    out = Path(log).with_suffix('.png')
    args = {'input_path': Path(src).resolve().as_posix(), 'output_path': out.resolve().as_posix(), 'upscale_factor': times, 'creativity': FREEDOM,
            'dit_path': (base / 'models' / MODEL).as_posix(), 'vae_path': vae.as_posix()}
    cmd = [str(exe), '-M', 'dgl', '--script', str(Path(__file__).with_name('lift.dgl'))]
    for k, v in args.items():
        cmd += ['--dgl-arg', f'{k}={v}']
    env = dict(os.environ)
    env['PATH'] = os.pathsep.join([str(pm / 'cudart'), str(base / 'cudart'), str(base / 'bin'), env.get('PATH', '')])
    with open(log, 'w', encoding='utf-8', errors='ignore') as f:
        r = subprocess.run(cmd, cwd=str(base), stdout=f, stderr=subprocess.STDOUT, env=env)
    if r.returncode or not out.exists():
        tail = Path(log).read_text(encoding='utf-8', errors='ignore').strip().splitlines()[-5:]
        raise SystemExit('The quality lift stopped. Its last lines:\n' + '\n'.join(tail) +
                         '\nIf it ran out of memory: close what uses the graphics card, or lift a smaller piece.')
    return read(out)


def lift(src, out, times=None, scene=False, game_character=False, game=None, who=None, real=(), say=print):
    src, out = Path(src), Path(out)
    both = read(src, cv2.IMREAD_UNCHANGED)
    img, shape = read(src), both[..., 3] if both.ndim == 3 and both.shape[2] == 4 else None        # a cut-out grows with its shape
    face = alike.steady_print(img)
    if face is not None and not scene and origin.of(src)['from'] != 'scene':
        origin.face_may_change(src, game_character)
    if not config.settings().get('lift', True):
        raise SystemExit('The quality lift is switched off (settings "lift"): enlarge it with: python run.py sharpen')
    h, w = img.shape[:2]
    if times is None:
        times = 4 if h * w * 16 <= MOST else 2
    if h * w * times * times > MOST:
        raise SystemExit(f'{src.name} is {w} x {h}: {times} times that is too big for a 4 GB graphics card. '
                         + ('Lift it 2 times (--times 2).' if times == 4 and h * w * 4 <= MOST else 'It is big enough already.'))
    t = time.time()
    with tempfile.TemporaryDirectory(prefix='gravity-') as d:
        plain = write(Path(d) / 'in.png', img[..., :3])
        done = fine_only(img, run(plain, times, Path(d) / 'lift.log'), times)
    said = ''
    if face is not None and not scene:
        now = alike.steady_print(done)
        n = alike.number(face, now) if now is not None else 0.0
        real = [Path(p) for p in real] or (gamefaces.guides(game, who) if game and who else [])
        prints = [v for v in (alike.steady_print(read(p)) for p in real) if v is not None]
        falls = max((alike.number(v, face) for v in prints), default=0) - max((alike.number(v, now) for v in prints), default=0) if prints and now is not None else 0
        if n < alike.pass_mark(prints or [face]) or falls > FALLS:
            say(f'{src.name}: the better picture is no longer clearly the same person ({n:.2f} to the original'
                + (f', {falls:.2f} further from the other real pictures' if prints else '') + '). Dropped: use sharpen for this one.')
            return None
        said = f', still the same person ({n:.2f} to the original' + (f', {-falls:+.2f} to the other real pictures' if prints else '') + ')'
        if falls > LOOK:
            said += '. LOOK: it moved a little away from the others'
    write(out, done if shape is None else np.dstack([done, grow_shape(shape, img, done)]))
    origin.made(out, src, 'lift')
    say(f'{out}: {times} times bigger, only the fine detail is new{said}; {time.time() - t:.0f} s')
    return out
