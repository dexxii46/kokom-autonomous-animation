import json, os, subprocess
from pathlib import Path
from dotenv import load_dotenv
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
approval_path = ROOT / "output" / "approval.json"
if not approval_path.exists(): raise SystemExit("No approval.json. Generate assets first.")
a = json.loads(approval_path.read_text(encoding="utf-8"))
if a.get("status") != "approved" or a.get("approved_by_user") is not True:
    raise SystemExit("Render blocked: user approval is not complete.")
blender = os.getenv("BLENDER_BIN", "blender")
script = ROOT / "blender" / "stickman_scene.py"
blend = ROOT / "output" / "blender" / "stickman_poc.blend"
renders = ROOT / "output" / "renders"
blend.parent.mkdir(parents=True, exist_ok=True); renders.mkdir(parents=True, exist_ok=True)
cmd = [blender, "--background", "--python", str(script), "--", "--background-image", str(ROOT / "output/assets/scene_background.png"), "--blend-output", str(blend), "--render-dir", str(renders)]
subprocess.run(cmd, check=True)
print("Blender POC finished:", blend)
