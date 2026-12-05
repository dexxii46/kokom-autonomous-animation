# Kokom Autonomous Animation

## Locked specification
- Design A: flat 3D stickman; large off-white round head, minimal black face, thin near-black limbs, simple flat-shaded torso.
- Character exists in a 3D environment.
- Vertical 9:16, 1080x1920, 30fps.
- Phase 1: one 5-second POC. Production target: 50–60 seconds (see Story blueprint).
- Approval mode: user must explicitly approve generated assets before rendering.

## Story blueprint (user-defined, locked)
- Language: Malay (Bahasa Melayu) for narration, script and captions.
- Duration: 50–60 seconds per video.
- Hook: the first 3 seconds; narration must open with "Bayangkan..." or "Pernah tak...".
- Structure: hook (0–3 s) → story progression → payoff/ending within 50–60 s.
- Phase 1 POC: the 5-second test renders the opening, i.e. the 3-second hook plus the first beat.
- Voiceover: ElevenLabs cloned voice "Suara Aku" (voice_id `hkFe0NQxVRn7UQ6sL1FT`, Malay) through Claude's ElevenLabs connector. Ask before generating speech (uses credits).

## Visual consistency
- The stickman is built only from code in `blender/stickman_scene.py`; Gemini never draws characters, so he looks identical in every scene.
- One 9:16 Gemini background plate is reused across shots via camera presets (`--shot wide|medium|close|angle`).
- Free alternative (current choice, Gemini key is on the free tier with 0 image quota): procedural 3D sets in Blender (`blender/bedroom_set.py`, `--set bedroom`). Preview with `scripts/preview_set.py`, which sets approval to `pending`; the same approval gate applies.

## Workflow
1. Receive one title.
2. Produce a short Malay script and one-scene plan for Phase 1.
3. Generate only the required background/reference asset.
4. Set `output/approval.json` to `pending`.
5. Stop and ask the user to inspect and approve/reject the asset.
6. Never self-approve or bypass the approval gate.
7. Render only when status is exactly `approved` and `approved_by_user` is true.
8. Report failures honestly; never claim rendering/upload succeeded without verification.

## Cost and security
- One Gemini image per POC run; no paid video-generation API in Phase 1.
- Read secrets only from `.env`; never print or commit API keys.
- Ask before increasing image count, resolution or paid model tier.
- Existing Claude→ElevenLabs connection is not automatically available to this standalone Python project.
- Google Flow is a creative app, not assumed to be a callable API in this repository.

## Implementation
Use `google-genai` for Gemini image generation and Blender Python for procedural 3D geometry/rendering. Keep modules ready for later ElevenLabs, Drive upload, lip-sync and facial rigging.
