"""Only bound in disposable synthetic projects. All usage here is fictional."""
import json
import sys
from pathlib import Path

args = sys.argv[1:]
scenario = args.pop(0) if args[0] != "exec" else "normal"
assert args[:3] == ["exec", "--ephemeral", "--json"]
assert 'service_tier="default"' in args and "features.multi_agent=false" in args
model = args[args.index("--model") + 1]
effort = next(arg for arg in args if arg.startswith("model_reasoning_effort="))
mode = args[args.index("--sandbox") + 1]
path = Path(args[args.index("--output-last-message") + 1])
prompt = sys.stdin.read()
assert "M01/r1/package.json" in prompt and "WORKER.md" in prompt
assert '"artifacts":' not in prompt and '"observed":' not in prompt
if scenario == "routing":
    assert model == ("worker-test" if mode == "workspace-write" else "review-test")
    assert effort.endswith('"low"' if mode == "workspace-write" else '"high"')
print(json.dumps(dict(type="thread.started", model=model)))
print(json.dumps(dict(type="turn.started")))
print(json.dumps(dict(type="item.completed", text="unpublished simulator transcript")))
if scenario != "missing":
    print(json.dumps(dict(type="turn.completed", usage=dict(input_tokens=80, cached_input_tokens=50,
                                                          output_tokens=20, reasoning_output_tokens=8))))
if scenario == "failure" or (scenario == "review-failure" and mode == "read-only"):
    sys.exit(1)
if mode == "workspace-write":
    if '"id":"U1"' in prompt:
        marker, value = Path("Modules/Actions/marker.txt"), "lifecycle"
    else:
        marker, value = Path("Game/Policy/marker.txt"), "title"
    marker.parent.mkdir(parents=True, exist_ok=True)
    if scenario == "retry" and not marker.exists() and value == "lifecycle":
        value = "broken"
    marker.write_text(value)
    reply = dict(outcome="IMPLEMENTED", summary=str(marker), limitations=["Simulated agent"])
else:
    assert mode == "read-only" and '"receipt":' in prompt
    reply = dict(verdict="PASS", findings=[], criteria=["Neutral", "Specific", "Inspect"],
                 evidence=["Simulated read-only review"])
path.write_text(json.dumps(reply))
