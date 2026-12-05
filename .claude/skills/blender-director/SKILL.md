---
name: blender-director
description: Build and render the flat 3D stickman POC using Blender Python.
---
# Blender Director
- Check `output/approval.json` before rendering.
- Refuse to render unless status is `approved` and `approved_by_user` is true.
- Use `blender/stickman_scene.py` through `scripts/run_blender_poc.py`.
- Render 1080x1920, 30fps, 5 seconds.
- Keep scripts deterministic and save the `.blend` file.
- Report errors and render time honestly.
