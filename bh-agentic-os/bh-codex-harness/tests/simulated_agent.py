"""Only bound in disposable synthetic projects. All usage here is fictional."""
import json
import sys
import uuid
from pathlib import Path

args = sys.argv[1:]
scenario = args.pop(0) if args[0] != "exec" else "normal"
assert args[:3] == ["exec", "--ephemeral", "--json"]
assert 'service_tier="default"' in args and "features.multi_agent=false" in args
model = args[args.index("--model") + 1]
effort = next(arg for arg in args if arg.startswith("model_reasoning_effort="))
mode = args[args.index("--sandbox") + 1]
path = Path(args[args.index("--output-last-message") + 1])
prompt = sys.stdin.buffer.read().decode("utf8")
isolated = "--skip-git-repo-check" in args
if isolated:
    assert mode == "read-only" and not list(Path.cwd().iterdir())
    assert {"--ignore-user-config", "--no-read-memories", "features.shell_tool=false",
            'web_search="disabled"', "mcp_servers={}"} <= set(args)
    assert "unpublished simulator transcript" not in prompt and ".bh/runtime/agents" not in prompt
    packet = json.loads(prompt[prompt.index('{"package":'):])
    assert packet["package"]["id"] == "M01" and packet["receipt"]["candidate"]
    assert set(packet["changes"]) == {"Modules/Actions/marker.txt", "Game/Policy/marker.txt"}
else:
    assert "M01/r1/package.json" in prompt and "WORKER.md" in prompt
    assert '"artifacts":' not in prompt and '"observed":' not in prompt
if scenario == "routing":
    assert model == ("worker-test" if mode == "workspace-write" else "review-test")
    assert effort.endswith('"low"' if mode == "workspace-write" else '"high"')
thread = dict(type="thread.started", model=model, thread_id=uuid.uuid4().hex)
if isolated and scenario == "missing-id":
    del thread["thread_id"]
if scenario == "reused" and (isolated or '"id":"U1"' in prompt):
    thread["thread_id"] = "same-session"
if isolated and scenario == "wrong-model":
    thread["model"] = "other-model"
print(json.dumps(thread))
print(json.dumps(dict(type="turn.started")))
kind = "command_execution" if isolated and scenario == "tool" else "agent_message"
print(json.dumps(dict(type="item.completed", item=dict(type=kind, text="unpublished simulator transcript"))))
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
    if scenario == "escalate" and effort.endswith('"xhigh"') and value == "title":
        value = "broken"
    if '"last_review":"ISSUES"' in prompt and scenario != "stalled":
        if scenario != "external":
            assert '"finding_count":5' in prompt and "review_source" in prompt
        value += "\n"
    marker.write_text(value)
    reply = dict(outcome="IMPLEMENTED", summary=str(marker), limitations=["Simulated agent"])
elif isolated:
    pending = packet["outstanding"]
    findings = []
    if (scenario in ("issue", "stalled", "missing-resolution", "escalate") and not pending) or scenario == "repeat":
        findings = [dict(id="R" + str(i), criterion="Neutral", path="Modules/Actions/marker.txt",
                         detail="Simulated defect " + str(i), reproducer="Check boundary " + str(i))
                    for i in range(5)]
    reply = dict(verdict="ISSUES" if findings else "PASS", findings=findings,
                 criteria=["Neutral", "Specific", "Inspect"],
                 human_pending=[] if scenario == "false-human" else ["Inspect"],
                 specification="Both named probes passed. Producer inspection is pending.",
                 quality="Reviewed both owned text files.",
                 resolved=[] if findings or scenario == "missing-resolution" else
                 [dict(id=x["id"], evidence="Verified correction") for x in pending])
    if scenario == "blocked":
        reply["verdict"] = "BLOCKED"
else:
    assert mode == "read-only" and '"receipt":' in prompt
    reply = dict(verdict="PASS", findings=[], criteria=["Neutral", "Specific", "Inspect"],
                 evidence=["Simulated read-only review"])
path.write_text(json.dumps(reply))
