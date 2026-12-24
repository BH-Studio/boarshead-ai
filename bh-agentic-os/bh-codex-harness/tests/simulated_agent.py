"""Only used with synthetic=true to test the CLI protocol and sandbox selection."""
import json
import sys
from pathlib import Path

args = sys.argv[1:]
assert args[0:2] == ["exec", "--ephemeral"]
mode = args[args.index("--sandbox") + 1]
path = Path(args[args.index("--output-last-message") + 1])
prompt = sys.stdin.read()
assert "M01/r1/package.json" in prompt
if mode == "workspace-write":
    if "'id': 'U1'" in prompt:
        marker, value = Path("Modules/Actions/marker.txt"), "lifecycle"
    else:
        marker, value = Path("Game/Policy/marker.txt"), "title"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(value)
    reply = dict(outcome="IMPLEMENTED", summary=str(marker), limitations=["Simulated agent"])
else:
    assert mode == "read-only"
    reply = dict(verdict="PASS", findings=[], criteria=["Neutral", "Specific", "Inspect"],
                 evidence=["Simulated read-only review"])
path.write_text(json.dumps(reply))
