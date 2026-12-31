# Installation

## 1. Gravity itself
```
python install.py
```
It makes Gravity's own Python environment (`.venv`, about 270 MB), installs four libraries and puts four small
models in `~/.cache/gravity/models`: the face finder (230 KB), the face match for `alike` and the gate (39 MB), the
expression model that says which feeling is on a face (16 MB; EmotiEffLib, Apache 2.0), and the hand finder that tells a blurred hand
from an arm (4 MB; from OpenCV's model collection, Apache 2.0; without it a blurred hand is a question, not a stop). Run it again any time; it is safe.

## 2. The big tools (yours to place; on a drive with space)
Their paths go into `settings.local.json` (private), under `"tools"`:

| Tool | For | Size | Key in settings |
|---|---|---|---|
| The cut-out model (BiRefNet "general", as an .onnx file; MIT licence) | `cut`: a person or thing out of its background | 1 GB | `cutout_model`: the .onnx file |
| The sharpening program (Real-ESRGAN, the ncnn-vulkan build; BSD licence) | `sharpen`: 4 times bigger and sharp | 50 MB | `sharpen`: the .exe; `sharpen_card`: the graphics card's number (on a laptop with two, the NVIDIA one is often 1) |
| The picture model (stable-diffusion.cpp with two models: Z-Image-Turbo and FLUX.2 klein 4B, both Apache 2.0) | `scene`, `blend`: what no real picture can give | 13 GB | `picture_model`: a folder with `bin/` (sd-cli), `cudart/` (the NVIDIA libraries) and `models/` |

**A second set of weights for the cut-out (only if you want to compare):** the same model comes in other trainings, one for people and one for fine
hair, on its own page (https://github.com/ZhengPeng7/BiRefNet/releases, "v1", MIT licence, about 1 GB each:
`BiRefNet-portrait-epoch_150.onnx`, `BiRefNet-matting-epoch_100.onnx`). Put the file's path under `"cutout_model_2"`; `cut <picture> --ways`
then shows it beside the others. Not tried yet. One cut needs about 7 GB of memory; two never run at once.

The picture model's folder must hold, in `models/`: `z_image_turbo-Q3_K.gguf`, `Qwen3-4B-Instruct-2507-Q4_K_M.gguf`,
`ae.safetensors`, `flux-2-klein-4b-Q4_0.gguf`, `Qwen3-4B-Q4_K_M.gguf`, `flux2-vae.safetensors`. These sizes run on a
graphics card with 4 GB: a 1280 x 720 scene in about a minute.

### Two optional tools (for faces of a game's characters)
Gravity makes thumbnails without them. With them it can give a character the feeling an idea needs, and make an old
picture better without changing who is in it.

| Tool | For | Size | Key in settings |
|---|---|---|---|
| The face mover (LivePortrait; code and models under the MIT licence) | `feel`: a feeling on a real picture of a character, the head turned a little | 5.3 GB with its own Python | `face_mover`: its folder |
| The quality lift (Kandinsky ImageSR 2.0 Flash, the INT8 file, MIT; run by stable-diffusion.cpp, MIT) | `lift`: a head or a drawn scene 2 or 4 times bigger with real detail | 2.7 GB | `quality_lift`: its folder |

**The face mover's folder** needs three things (paste these one after the other, inside an empty folder of your choice; for a
card that is not NVIDIA leave out the `--index-url` part, then use `--cpu`):
```
git clone https://github.com/KlingAIResearch/LivePortrait src/LivePortrait
python -m venv venv
venv/Scripts/python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu126
venv/Scripts/python -m pip install onnxruntime opencv-python numpy scipy imageio pyyaml rich tqdm pillow
```
and the models from https://huggingface.co/KlingTeam/LivePortrait, into `weights/`, with their folders as they are there:
`liveportrait/base_models/` (4 files), `liveportrait/retargeting_models/` (1 file) and `liveportrait/landmark.onnx`.
**Leave the folder `insightface` out:** those files may not be used by a channel that earns money. Gravity never loads them; it finds
the face with its own small face finder.

**The quality lift's folder** needs `bin/` (a build of stable-diffusion.cpp from December 2026 or later, with `sd-cli`; the usual one for
your graphics card from its releases page: https://github.com/leejet/stable-diffusion.cpp/releases) and `models/` with
`Kandinsky-ImageSR-2.0-Flash-INT8-ConvRot.safetensors` from
https://huggingface.co/kandinskylab/Kandinsky-ImageSR-2.0-Flash-INT8-ConvRot. It uses `ae.safetensors` and the NVIDIA libraries
of the picture model above. A 4 GB card is just enough: close everything else that uses it.

Without a tool, its commands say so in plain words; everything else works (`build`, `check`, `video`, `faces`,
`stills`). Without the face mover: `feel` can still pick a real picture that has the feeling. Without the quality lift: `sharpen`.

## 3. The film database key (free)
`stills` asks the film database (TMDB) for a film's pictures. Make a free key on its website (Settings, API) and
either put it in `keys.json` in this folder as `{"tmdb": "..."}` (private, never on GitHub), or name a file that
holds a line `TMDB_API_KEY=...` in `settings.local.json` under `"keys_file"`. Gravity never prints a key.

## 4. Optional
- `channel` (a channel's thumbnails by views) needs yt-dlp: `.venv/Scripts/python -m pip install yt-dlp`.
- `"references"` in `settings.local.json`: a folder where `channel` results live. Their thumbnails stand beside
  yours in `check`.
- `"face_bank"`: the folder of your posed expressions (`docs/face-bank-guide.md`).
- `"games"`: the folder for the pictures of games' characters and places (`faces --game`), a few MB for each character. Empty: Gravity's
  cache folder.
- The words' font: `"font"` in `settings.local.json` (a .ttf file). The usual one is Impact.

## 5. Moving to another computer
Copy the folder, run `python install.py`, and copy `settings.local.json`, `CLAUDE.local.md` and (if you use it)
`keys.json` by hand: they are private and not on GitHub.
