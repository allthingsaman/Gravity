# Installation

## 1. Gravity itself
```
python install.py
```
It makes Gravity's own Python environment (`.venv`, about 270 MB), installs four libraries and puts two small face
models in `~/.cache/gravity/models`: the face finder (230 KB) and the face match for `alike` (39 MB). Run it again any time; it is safe.

## 2. The big tools (yours to place; on a drive with space)
Their paths go into `settings.local.json` (private), under `"tools"`:

| Tool | For | Size | Key in settings |
|---|---|---|---|
| The cut-out model (BiRefNet "general", as an .onnx file; MIT licence) | `cut`: a person or thing out of its background | 1 GB | `cutout_model`: the .onnx file |
| The sharpening program (Real-ESRGAN, the ncnn-vulkan build; BSD licence) | `sharpen`: 4 times bigger and sharp | 50 MB | `sharpen`: the .exe; `sharpen_card`: the graphics card's number (on a laptop with two, the NVIDIA one is often 1) |
| The picture model (stable-diffusion.cpp with two models: Z-Image-Turbo and FLUX.2 klein 4B, both Apache 2.0) | `scene`, `blend`: what no real picture can give | 13 GB | `picture_model`: a folder with `bin/` (sd-cli), `cudart/` (the NVIDIA libraries) and `models/` |

The picture model's folder must hold, in `models/`: `z_image_turbo-Q3_K.gguf`, `Qwen3-4B-Instruct-2507-Q4_K_M.gguf`,
`ae.safetensors`, `flux-2-klein-4b-Q4_0.gguf`, `Qwen3-4B-Q4_K_M.gguf`, `flux2-vae.safetensors`. These sizes run on a
graphics card with 4 GB: a 1280 x 720 scene in about a minute.

Without a tool, its commands say so in plain words; everything else works (`build`, `check`, `video`, `faces`,
`stills`).

## 3. The film database key (free)
`stills` asks the film database (TMDB) for a film's pictures. Make a free key on its website (Settings, API) and
either put it in `keys.json` in this folder as `{"tmdb": "..."}` (private, never on GitHub), or name a file that
holds a line `TMDB_API_KEY=...` in `settings.local.json` under `"keys_file"`. Gravity never prints a key.

## 4. Optional
- `channel` (a channel's thumbnails by views) needs yt-dlp: `.venv/Scripts/python -m pip install yt-dlp`.
- `"references"` in `settings.local.json`: a folder where `channel` results live. Their thumbnails stand beside
  yours in `check`.
- `"face_bank"`: the folder of your posed expressions (`docs/face-bank-guide.md`).
- The words' font: `"font"` in `settings.local.json` (a .ttf file). The usual one is Impact.

## 5. Moving to another computer
Copy the folder, run `python install.py`, and copy `settings.local.json`, `CLAUDE.local.md` and (if you use it)
`keys.json` by hand: they are private and not on GitHub.
