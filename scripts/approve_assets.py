import argparse, json
from pathlib import Path
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "output" / "approval.json"
p = argparse.ArgumentParser()
g = p.add_mutually_exclusive_group(required=True)
g.add_argument("--approve", action="store_true")
g.add_argument("--reject", action="store_true")
p.add_argument("--note", default="")
a = p.parse_args()
if not FILE.exists(): raise SystemExit("Generate assets first.")
data = json.loads(FILE.read_text(encoding="utf-8"))
data["status"] = "approved" if a.approve else "rejected"
data["approved_by_user"] = bool(a.approve)
data["note"] = a.note
data["decision_at"] = datetime.now(timezone.utc).isoformat()
FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
print("Approval status:", data["status"])
