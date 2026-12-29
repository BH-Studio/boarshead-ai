"""Synthetic evidence producer. Runs against text markers in a throwaway Git game."""
import json
import os
import sys
from pathlib import Path

out = Path(os.environ["BH_RESULT"])
if sys.argv[1] == "first":
    text = Path("Modules/Actions/marker.txt").read_text().strip()
    out.write_text(json.dumps({"observations": [text]}), encoding="utf8")
elif sys.argv[1] == "second":
    ok = Path("Game/Policy/marker.txt").read_text().strip() == "title"
    case = "" if ok else "<failure/>"
    out.write_text(f'<testsuite><testcase name="PolicyMarker">{case}</testcase></testsuite>', encoding="utf8")
else:
    raise SystemExit(2)
