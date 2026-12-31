"""Runs INSIDE the face mover's own Python (settings "tools" -> "face_mover"), never in Gravity's: one real face in, the same
face moved a few ways out. Started by gravity/mover.py with a job file; it knows nothing of Gravity.

The mover is LivePortrait (code and weights: MIT). Its usual face finder may not be used on a channel that earns money, so it
is not loaded here: YuNet (MIT) finds the face, and the mover's own points model (MIT) finds its 203 points."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

job = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
tool, out = Path(job['tool']), Path(job['out'])
weights = tool / 'weights' / 'liveportrait'
sys.path.insert(0, str(tool / 'src' / 'LivePortrait'))

import onnxruntime as ort                                                                  # noqa: E402
import torch                                                                               # noqa: E402
from src.config.inference_config import InferenceConfig                                    # noqa: E402
from src.live_portrait_wrapper import LivePortraitWrapper                                  # noqa: E402
from src.utils.camera import get_rotation_matrix                                           # noqa: E402
from src.utils.crop import _transform_pts, crop_image, prepare_paste_back                  # noqa: E402


def read(p):
    return cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_COLOR)


def write(p, img):
    cv2.imencode('.png', img)[1].tofile(str(p))


def points(rgb):
    h, w = rgb.shape[:2]
    s = 640 / max(h, w)
    small = cv2.resize(rgb[..., ::-1], (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    finder = cv2.FaceDetectorYN.create(job['finder'], '', (small.shape[1], small.shape[0]), 0.5, 0.3, 50)
    found = finder.detect(np.ascontiguousarray(small))[1]
    if found is None:
        sys.exit('NO FACE')
    five = max(found, key=lambda r: r[2] * r[3])[4:14].reshape(5, 2) / s
    lm = ort.InferenceSession(str(weights / 'landmark.onnx'), providers=['CPUExecutionProvider'])
    pts, scale = five.astype(np.float32), 3.4
    for _ in range(4):
        c = crop_image(rgb, pts, dsize=224, scale=scale, vy_ratio=-0.1)
        o = lm.run(None, {'input': (c['img_crop'].astype(np.float32) / 255).transpose(2, 0, 1)[None]})[2]
        pts = _transform_pts(o[0].reshape(-1, 2) * 224, c['M_c2o']).astype(np.float32)
        scale = 1.5
    return pts


base = weights / 'base_models'
cpu = job.get('cpu') or not torch.cuda.is_available()
cfg = InferenceConfig(checkpoint_F=str(base / 'appearance_feature_extractor.pth'), checkpoint_M=str(base / 'motion_extractor.pth'),
                      checkpoint_G=str(base / 'spade_generator.pth'), checkpoint_W=str(base / 'warping_module.pth'),
                      checkpoint_S=str(weights / 'retargeting_models' / 'stitching_retargeting_module.pth'),
                      flag_force_cpu=cpu, flag_use_half_precision=not cpu)
w = LivePortraitWrapper(cfg)
rgb = np.ascontiguousarray(read(job['picture'])[..., ::-1])
full = rgb.shape[:2]
lmk = points(rgb)
c = crop_image(rgb, lmk, dsize=1024, scale=2.3, vy_ratio=-0.125, flag_do_rot=True)
corners = _transform_pts(np.array([[0, 0], [1024, 0], [0, 1024], [1024, 1024]], np.float32), c['M_c2o'])
pad = int(np.ceil(max(0, -corners.min(), corners[:, 0].max() - full[1], corners[:, 1].max() - full[0])))
if pad:                                                     # a head near the edge: the picture goes on beyond it, not black
    rgb = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    lmk = lmk + pad
    c = crop_image(rgb, lmk, dsize=1024, scale=2.3, vy_ratio=-0.125, flag_do_rot=True)
back = np.linalg.inv(np.diag([.5, .5, 1]) @ c['M_o2c'])                                    # from the 512 head to the whole picture
I = w.prepare_source(cv2.resize(c['img_crop'], (256, 256), interpolation=cv2.INTER_AREA))
info = w.get_kp_info(I)
feature, start = w.extract_feature_3d(I), w.transform_keypoint(info)
H, W = rgb.shape[:2]
mask = prepare_paste_back(cfg.mask_crop, back, (W, H))
write(out / 'head-before.png', cv2.resize(c['img_crop'], (512, 512), interpolation=cv2.INTER_AREA)[..., ::-1])
for n, m in enumerate(job['moves']):
    d = info['exp'] + torch.tensor(m['move'], dtype=info['exp'].dtype, device=info['exp'].device).reshape(1, 21, 3)
    R = get_rotation_matrix(info['pitch'] + m.get('nod', 0), info['yaw'] + m.get('turn', 0), info['roll'])
    x = w.stitching(start, info['scale'] * (info['kp'] @ R + d) + info['t'])
    head = w.parse_output(w.warp_decode(feature, start, x)['out'])[0]
    write(out / f'head-{n}.png', head[..., ::-1])
    if m.get('whole', True):
        big = cv2.warpAffine(head, back[:2], (W, H), flags=cv2.INTER_CUBIC)
        whole = np.clip(mask * big + (1 - mask) * rgb, 0, 255).astype(np.uint8)[..., ::-1]
        write(out / f'whole-{n}.png', whole[pad:pad + full[0], pad:pad + full[1]])
(out / 'done.json').write_text(json.dumps({'moves': len(job['moves']), 'card': not cpu}))
