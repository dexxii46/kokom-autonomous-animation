# Kokom Autonomous Animation — Phase 1 POC

**Visual:** Design A — flat 3D stickman in a 3D environment.  
**Approval:** User approval required for each generated scene asset.  
**Phase 1 target:** one 5-second vertical proof-of-concept shot.

This starter project demonstrates the title → Gemini background → explicit approval → Blender render path. It is not yet a complete 30–45 second production system. Production facial rigging, lip-sync, ElevenLabs rendering, captions, Google Drive upload and multi-scene orchestration are later phases.

## Architecture
1. Claude writes a short scene plan from a title.
2. Gemini generates one 9:16 environment/background image.
3. `output/approval.json` is set to `pending`.
4. You inspect the asset and explicitly approve it.
5. Blender creates a simple flat-3D stickman and renders a 5-second test.

## Requirements
- Python 3.10+
- Blender 4.2+ installed on a computer/cloud worker (not Android)
- Gemini API key from Google AI Studio
- Claude Code
- Optional FFmpeg for MP4 assembly

Gemini image generation uses Google's `google-genai` SDK. Current documentation: https://ai.google.dev/gemini-api/docs/image-generation  
Blender background rendering documentation: https://docs.blender.org/manual/en/latest/advanced/command_line/render.html

## Install — Windows PowerShell
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Install — macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set `GEMINI_API_KEY`. Never commit `.env` to GitHub. Set `BLENDER_BIN` to the Blender executable if it is not on PATH.

## Run
Generate one scene asset:
```bash
python scripts/generate_scene_asset.py --title "Pengawal penjara yang terlalu jujur" --scene "A quiet city street outside a small guard post at late afternoon"
```
Inspect `output/assets/scene_background.png`. Approve only if it looks right:
```bash
python scripts/approve_assets.py --approve
```
Or reject:
```bash
python scripts/approve_assets.py --reject --note "Background too busy; simplify it"
```
Render the Blender POC (blocked until approved):
```bash
python scripts/run_blender_poc.py
```

Optional MP4 assembly:
```bash
ffmpeg -framerate 30 -i output/renders/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -movflags +faststart output/kokom_poc.mp4
```

## Claude Code
Open Claude Code in this repository. It reads `CLAUDE.md` and the six Skills under `.claude/skills/`.
Suggested prompt:
> Tajuk: Pengawal penjara yang terlalu jujur. Buat satu scene 5 saat untuk POC. Jana background dengan Gemini, tunjukkan aset kepada saya dan tunggu approval sebelum render Blender.

## Phase 1 acceptance checklist
- [ ] Gemini generates one usable 9:16 background.
- [ ] Approval state starts as `pending`.
- [ ] Blender render is blocked unless explicitly approved.
- [ ] Blender creates a simple 3D stickman with a basic gesture.
- [ ] Output is 1080×1920, 30fps, 5 seconds.
- [ ] User compares the output with the reference before Phase 2.

## Cost controls
Phase 1 makes one image-generation call per test and does not call Kling/Higgsfield. Confirm current Gemini API model availability and pricing in Google AI Studio before batch usage. This is a local starter kit, not a deployed cloud service. A 5-second test does not prove 5 videos/day throughput; benchmark rendering and asset cost first.

## Cloud mode (phone-controlled, no local computer)
Runs inside a Claude Code cloud session. The environment's setup script installs Blender 4.5 LTS, FFmpeg and the Python packages, and creates a placeholder `.env`.
- `GEMINI_API_KEY` is **not** stored in the repo or in `.env`. It is saved as a network secret on the cloud environment (host `generativelanguage.googleapis.com`, header `x-goog-api-key`) and injected by the proxy; `.env` holds only the placeholder `injected-by-cloud-proxy`.
- No GPU: EEVEE renders on CPU at ~14 s/frame with `RENDER_SAMPLES=16` (default), so the 5-second POC takes ~35 minutes.
- `scripts/run_blender_poc.py` renders the 150 frames and then builds `output/kokom_poc.mp4` with FFmpeg.
- ElevenLabs voiceover (Phase 2) runs through Claude's ElevenLabs connector, not from the Python scripts.
