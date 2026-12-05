import argparse, json, os
from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
ASSETS = OUT / "assets"
APPROVAL = OUT / "approval.json"

def main():
    load_dotenv(ROOT / ".env")
    key = os.getenv("GEMINI_API_KEY")
    if not key or key == "replace_me":
        raise SystemExit("Set GEMINI_API_KEY in .env first.")
    p = argparse.ArgumentParser()
    p.add_argument("--title", required=True)
    p.add_argument("--scene", required=True)
    args = p.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image")
    client = genai.Client(api_key=key)
    prompt = f'''Create a clean stylized 3D animated-film environment background for a vertical 9:16 storytelling video.\nStory: {args.title}\nScene: {args.scene}\nUse simple readable shapes, cinematic natural lighting, clear depth and perspective. No people, characters, text, logos or watermark. Keep the lower-middle area reasonably clear for a small flat 3D stickman. This is a background plate for Blender, not a finished video frame.'''
    response = client.models.generate_content(
        model=model, contents=prompt,
        config=types.GenerateContentConfig(response_modalities=["IMAGE"])
    )
    saved = False
    for part in response.parts:
        if part.inline_data is not None:
            part.as_image().save(ASSETS / "scene_background.png")
            saved = True
            break
    if not saved:
        raise RuntimeError("Gemini returned no image. Check model access and API response.")
    data = {
        "status": "pending", "approved_by_user": False, "note": "",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "title": args.title, "scene": args.scene,
        "assets": ["assets/scene_background.png"]
    }
    APPROVAL.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Generated {ASSETS / 'scene_background.png'}")
    print(f"Approval required: {APPROVAL}")

if __name__ == "__main__": main()
