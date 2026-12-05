import json, os, shutil, subprocess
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
set_args = ["--set", a["set"]] if a.get("set") else ["--background-image", str(ROOT / "output/assets/scene_background.png")]
cmd = [blender, "--background", "--python", str(script), "--", *set_args, "--blend-output", str(blend), "--render-dir", str(renders), "--samples", os.getenv("RENDER_SAMPLES", "16"), "--shot", os.getenv("SHOT", "wide")]
subprocess.run(cmd, check=True)
print("Blender POC finished:", blend)
frames = sorted(renders.glob("frame_*.png"))
if len(frames) != 150:
    raise SystemExit(f"Render incomplete: expected 150 frames, found {len(frames)}.")
ffmpeg = shutil.which(os.getenv("FFMPEG_BIN", "ffmpeg"))
if not ffmpeg:
    raise SystemExit("Frames rendered, but FFmpeg is not installed, so no MP4 was made.")
mp4 = ROOT / "output" / "kokom_poc.mp4"
subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-framerate", "30", "-i", str(renders / "frame_%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(mp4)], check=True)
print("MP4 ready:", mp4)
