"""Render free preview stills of the procedural 3D set and put them up for user approval.

No paid API is called. After this, the user must approve before run_blender_poc.py renders.
"""
import argparse, json, os, shutil, subprocess, tempfile
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "output" / "assets"
APPROVAL = ROOT / "output" / "approval.json"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--title", required=True)
    p.add_argument("--set", default="bedroom", choices=["bedroom"])
    p.add_argument("--shots", default="wide,close,angle")
    a = p.parse_args()
    load_dotenv(ROOT / ".env")
    blender = os.getenv("BLENDER_BIN", "blender")
    ASSETS.mkdir(parents=True, exist_ok=True)
    assets = []
    for shot in a.shots.split(","):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([blender, "--background", "--python", str(ROOT / "blender" / "stickman_scene.py"), "--",
                            "--set", a.set, "--shot", shot, "--frame-end", "1",
                            "--blend-output", str(Path(tmp) / "preview.blend"), "--render-dir", tmp],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            out = ASSETS / f"set_preview_{shot}.png"
            shutil.move(str(Path(tmp) / "frame_0001.png"), out)
        assets.append(f"assets/{out.name}")
        print("Preview:", out)
    APPROVAL.write_text(json.dumps({
        "status": "pending", "approved_by_user": False, "note": "",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "title": a.title, "set": a.set, "assets": assets,
    }, indent=2), encoding="utf-8")
    print(f"Approval required: {APPROVAL}")


if __name__ == "__main__": main()
