---
name: gemini-asset-generator
description: Generate scene backgrounds and references with the Gemini API, then request user approval.
---
# Gemini Asset Generator
- Run `scripts/generate_scene_asset.py`.
- Read credentials only from `.env`.
- Generate one 9:16 background per Phase 1 test.
- Set approval status to `pending`.
- Show the asset and STOP until the user explicitly approves or rejects it.
- Never self-approve.
