import argparse, json, os
from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
ASSETS = OUT / "assets"
APPROVAL = OUT / "approval.json"
ASPECT_RATIO = "9:16"  # TikTok vertical; must be requested explicitly or Gemini returns a square image


def build_prompt(title, scene):
    return f"""Create a stylized 3D animated-film environment: a single frame that looks like a modern cinematic 3D animated feature, with soft global illumination, gentle volumetric light and subtle depth of field.
Vertical 9:16 composition for a TikTok video.
Story: {title}
Scene: {scene}
Camera: eye-level, straight-on front view, medium-wide, with clear depth so the room reads as a real 3D space.
Composition: keep the centre and lower-middle of the frame open and uncluttered, with a clear floor area where a small character will be added later. Place furniture at the sides and back. Keep the top fifth of the frame calm and simple (plain wall or ceiling) so on-screen captions stay readable.
Style: clean, simple readable shapes, smooth matte materials, a limited soft colour palette and no visual noise. It must suit a minimal flat-shaded 3D stickman (large off-white round head, thin near-black limbs) and must not compete with him for attention.
Reuse: this background plate will be reused across several scenes with gentle camera moves and close-ups, so spread detail evenly and keep the lighting calm enough for both a tired-morning moment and a calm-night moment.
Strictly no people, characters, animals, text, letters, numbers, logos, watermarks or frame borders.
This is a background plate for Blender, not a finished video frame."""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--title", required=True)
    p.add_argument("--scene", required=True)
    p.add_argument("--print-prompt", action="store_true", help="Show the prompt and exit without calling Gemini (free).")
    args = p.parse_args()
    prompt = build_prompt(args.title, args.scene)
    model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image")
    if args.print_prompt:
        print(f"Model: {model}\nAspect ratio: {ASPECT_RATIO}\nImages: 1\n\n{prompt}")
        return

    # Approval gate: never generate a new (paid) image while one is still waiting for the user's decision.
    if APPROVAL.exists():
        current = json.loads(APPROVAL.read_text(encoding="utf-8"))
        if current.get("status") == "pending":
            raise SystemExit("An asset is still waiting for user approval. Approve or reject it before generating another.")

    load_dotenv(ROOT / ".env")
    model = os.getenv("GEMINI_IMAGE_MODEL", model)
    key = os.getenv("GEMINI_API_KEY")
    if not key or key == "replace_me":
        raise SystemExit("Set GEMINI_API_KEY in .env first.")
    from google import genai
    from google.genai import types

    ASSETS.mkdir(parents=True, exist_ok=True)
    client = genai.Client(api_key=key)
    response = client.models.generate_content(  # exactly one call, no automatic retries
        model=model, contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=types.ImageConfig(aspect_ratio=ASPECT_RATIO),
        ),
    )
    out_file = ASSETS / "scene_background.png"
    saved = False
    for part in response.parts or []:
        if part.inline_data is not None:
            part.as_image().save(out_file)
            saved = True
            break
    if not saved:
        raise RuntimeError("Gemini returned no image. Check model access and API response.")
    from PIL import Image
    with Image.open(out_file) as im:
        size = im.size
    data = {
        "status": "pending", "approved_by_user": False, "note": "",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "title": args.title, "scene": args.scene, "model": model,
        "aspect_ratio": ASPECT_RATIO, "image_size_px": list(size),
        "assets": ["assets/scene_background.png"]
    }
    APPROVAL.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Generated {out_file} ({size[0]}x{size[1]})")
    print(f"Approval required: {APPROVAL}")


if __name__ == "__main__": main()
