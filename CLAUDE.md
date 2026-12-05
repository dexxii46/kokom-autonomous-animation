# Kokom Autonomous Animation

## Locked specification
- Design A: flat 3D stickman; large off-white round head, minimal black face, thin near-black limbs, simple flat-shaded torso.
- Character exists in a 3D environment.
- Vertical 9:16, 1080x1920, 30fps.
- Phase 1: one 5-second POC. Later target: 30–45 seconds.
- Approval mode: user must explicitly approve generated assets before rendering.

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
