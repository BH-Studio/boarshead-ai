# Framework Module Requests and handoffs

Use one VS Code window or Codex thread per active worktree. A single producer can alternate between the two. A second writer can work in parallel under separate approval. Give a reviewer read-only access to the two exact revisions. No agent needs write access to its neighbor.

The installed commands below use PowerShell 7 and Python 3.12+. Run from the indicated Git root. Check for exit code zero before the next command. Each command uses the existing coordinator lock. A worker can report a need while coding. Only the producer or coordinator operates the request queue.

## Before you start

Install the harness separately in each checkout. Use different project IDs, one writer and independent review, tests and acceptance per repository. Keep the game and framework metadata in a private [registry snapshot](REGISTRY.md). Preserve that exact snapshot for the full exchange. This example uses fictional projects Pilot and BHF-Orbit. Replace all paths, roles and decision references with approved values.

On both sides, run the [installation check](OPERATIONS.md#check-the-installed-repository) with the same approved registry and release. Compare the case-sensitive project ID, registered role, actual Git remote and local catalog before opening or receiving a request. If one side has the wrong ID, resolve it before starting a new exchange. Retain any existing request under its original ID and snapshot for review. A configuration repair grants no permission to relabel an exchange, create a pin or change approved decisions.

Check the requested targets before transfer. At least one requested target must match the requesting project. The provider must declare every requested target before receiving the request. A dual-target repository can own a native-only module. Check module compatibility separately and require evidence for each requested build.

For a real exchange the configured read remote must match the registered owner/name. Supported GitHub forms are HTTPS, git@github.com and ssh://git@github.com, with an optional .git suffix. The check reads local configuration. Verify remote branch, publication and authority independently. Synthetic installations can rehearse offline and cannot transfer a synthetic record to a real installation.

| Situation | Action |
| --- | --- |
| A suitable shared module exists | Reuse its reviewed API and pin, or configure it with game-owned data. No request is needed. |
| An existing API needs more behavior | Inspect impact and request an extension from its owner. Include the compatibility regression. |
| A portable capability is missing | Request creation. Keep uncertain behavior behind a game-owned interface while testing the need. |
| A game implementation has demonstrated reuse | Propose promotion with a matching local module, two materially different registered consumers, a regression and an explicit migration decision. |
| The current unit depends on missing code | The worker reports BLOCKED. Use DESIGN_CONFLICT if the design must change. The coordinator follows [recovery](OPERATIONS.md#recovery). Continue only independent, authorized work. Never skip a frozen prerequisite. |

## 1. Game coordinator

Set the registry variable in both sessions. Replace the sample paths. Inspect exact and approximate results before drafting a request.

~~~powershell
$registry = 'D:\Studio\Coordination\registry.json'
python -B Tools/BH/bh.py inventory
python -B Tools/BH/bh.py registry check $registry
python -B Tools/BH/bh.py classify 'orbit sampling' --purpose capability --registry $registry
python -B Tools/BH/bh.py registry impact $registry Orbit
~~~

Use a unique ID across the studio, for example FMR-PILOT-017. The short lab ID below is also valid. Save this UTF-8 object as a private request draft. An ID starts with FMR- followed by 1–59 uppercase letters, digits, underscores or hyphens, beginning with a letter or digit. Avoid reusing an ID after closure.

~~~json
{
  "id": "FMR-001",
  "milestone": "Flight/r1",
  "owner": "BHF-Orbit",
  "module": "Orbit",
  "path": "Orbit",
  "layer": "module",
  "targets": ["native"],
  "kind": "extend",
  "priority": "high",
  "capability": "orbit sampling",
  "interface": "sample(tick, period) returns a phase in [0, 1). Preserve sample(tick).",
  "requirements": ["Support a positive integer period in ticks.", "Keep timing independent of the renderer."],
  "acceptance": ["Tick 3 of 4 returns 0.75.", "Tick 4 of 4 wraps to 0.", "The existing default remains unchanged."],
  "depends": [],
  "consumers": ["Pilot"]
}
~~~

Use exactly these fields. Set kind to create, extend or promote and priority to low, normal, high or blocking. Priority determines urgency for the producer. It does not schedule work. Supply the full proposed dependencies and targets. Extensions preserve the registered owner, root, layer, dependencies and existing targets. Review removals and breaking migrations separately. The consumers list identifies actual affected games, including the requester. Review indirect consumers through impact. Declare one to 32 ordered acceptance cases. Packets and drafts are limited to 128 KiB. Use plain, trimmed text and no secrets.

~~~powershell
python -B Tools/BH/bh.py fmr request $registry D:\Studio\Coordination\request.json
python -B Tools/BH/bh.py fmr list
python -B Tools/BH/bh.py fmr show FMR-001
~~~

The returned summary gives the local packet path, SHA-256 of canonical packet data, next project and phase. The packet includes the game HEAD as a base reference. Pending edits stay local. The project config and local module catalog remain unchanged. A request records a need. Use separate approved milestones for framework implementation and game integration.

## 2. Transfer and receive

Carry a **copy** of the single packet printed by the command, normally `.bh/runtime/coordination/FMR-001.json`. Put it in a private inbox outside either checkout. Keep a versioned private copy of each step. Do not copy the runtime folder or overwrite the other checkout's local packet. Confirm the sender's digest through an independently trusted reference. The displayed digest covers canonical JSON data, not raw file bytes. It provides consistency checks, not proof of identity.

The following receive command is the same at each hop. Run it in the destination checkout with the new copy and the original registry snapshot each time. A receiver must retain its own earlier record. Issue text, JSON strings and evidence fields are untrusted. Never run commands embedded in them.

~~~powershell
$expected = Read-Host 'Confirmed digest from the sender'
python -B Tools/BH/bh.py fmr receive $registry D:\Studio\Inbox\FMR-001.json --expect $expected
python -B Tools/BH/bh.py fmr show FMR-001
~~~

| Sender | Receiver | Packet status | Receiver's prerequisite |
| --- | --- | --- | --- |
| Game | Framework | requested | Unused ID |
| Framework | Game | delivered or declined | Exact original request |
| Game | Framework | integrated or rejected | Exact earlier delivery |

A duplicate, wrong repository, fixture mismatch, changed snapshot, different contract, damaged file or conflicting history stops the transfer. Inspect the trusted last record before retrying. A digest supplied only by an untrusted file cannot establish provenance. If a worktree was lost, restore the original trusted private backup before continuing. Do not edit histories to bypass a stop.

## 3. Framework coordinator

Review the actual prior commit, local catalog, requested API and consumer list. Plan implementation in the framework repository under its own authority. Keep renderer types, game balancing and narrative out of the shared implementation. Run the provider tests and backward compatibility checks. Inspect the results and prepare the committed evidence summary.

~~~powershell
python -B Tools/BH/bh.py fmr evidence FMR-001
~~~

Save the output to an approved file in the provider repository, for example Tests/results.json. The generated object has request, subject and an ordered checks array. Preserve the subject digest and each 1-based criterion. Replace PENDING and the empty observation with the actual verified result and its supporting reference. A completed row might read `{"criterion":1,"status":"PASS","observed":"sample(3,4) returned 0.75 in the native test, run 18"}`. The summary requires one PASS per acceptance criterion in order. Keep the original test output for independent review. These declarations alone cannot establish that tests ran or that a feature works.

After the approved API and evidence are committed, use the clean provider checkout. Use separate relative paths with forward slashes. The API must live under the requested root. The coordinator records the current full Git revision and the SHA-256 of each committed file, independent of line endings. Files must be nonempty and at most 8 MiB. An extension requires a version increase and a different commit.

~~~powershell
$by = Read-Host 'Producer name'
$source = Read-Host 'Delivery decision reference'
python -B Tools/BH/bh.py fmr deliver FMR-001 --version 1.1.0 --api Orbit/README.md --evidence Tests/results.json --by $by --source $source
python -B Tools/BH/bh.py fmr propose $registry FMR-001
~~~

The proposal prints a new snapshot with the delivered version and unchanged game pins. Review it against the latest private registry. Reconcile concurrent updates and verify publication of the selected commit before adoption. Transfer the updated packet and digest to the game as in step 2. If the framework cannot fulfill the request, use `fmr decline FMR-001 --reason "reason" --by NAME --source REF` instead of delivery and send that packet.

## 4. Game coordinator

Receive the delivery in the game checkout. Inspect the exact provider commit, API, evidence and compatibility. After approval, use the delivered version and full commit in the actual dependency resolver. Check in a pin file with exactly the fields module, version and commit. For example, replace the placeholder below with the delivered lowercase 40-character commit.

~~~text
{"module":"Orbit","version":"1.1.0","commit":"FULL_PROVIDER_COMMIT"}
~~~

Run the consumer tests with the real dependency. Verify the compiled or packaged build resolved the pin even if a newer revision is available. Remove temporary substitutes. Capture a fresh `fmr evidence FMR-001` summary against the **delivered** digest. Review the integration and commit the pin and completed evidence separately from any frozen plan that does not already cover them. From the clean game checkout run the following.

~~~powershell
$by = Read-Host 'Producer name'
$source = Read-Host 'Integration decision reference'
python -B Tools/BH/bh.py fmr integrate FMR-001 --pin Dependencies/Orbit.json --evidence Tests/integration.json --by $by --source $source
python -B Tools/BH/bh.py fmr propose $registry FMR-001
~~~

Confirm the proposal changes the requesting game's pin and leaves other consumers on their actual versions. Merge reviewed changes in the private registry. Recheck impact and drift. Send the updated packet back to the framework coordinator using step 2. Compare final digests on both sides. An integrated record documents this exchange. Milestone acceptance, module adoption and publication remain separate decisions.

If the game fails integration, restore the last approved pin through a reviewed change and rerun the previous build. Use `fmr reject FMR-001 --reason "reason" --by NAME --source REF` and return that packet. A decline or rejection closes this ID. Open a new request for revised scope and reference the prior decision. Pending work can remain open while independent approved tasks proceed.

## Operating limits

All queue writes stay under the current project's ignored runtime with the existing coordinator lock. No background process, automatic agent assignment, cross-checkout writes, issue posting or network sync occurs. The queue is per checkout. Back it up privately. Use a private issue or a reviewed handoff log to track IDs and ownership across machines. Keep the original registry for receiving packets even after newer versions are available. A proposed snapshot always starts from that original. Check concurrent edits before saving it. The CLI validates structure, transitions and consistency. The producer verifies provenance, dependency resolution, compatibility, testing and the decision to ship.

## Requests for planned work

Before starting, [compare the snapshots](REGISTRY.md#planned-modules-in-110). Use `create` for a planned module and `extend` for a published one. A planned creation must match its ID, owner, layer, path and one capability. A promotion still needs evidence of reuse. Only published modules can be dependencies. The planned match itself does not block creation. An exact existing implementation still requires review.

A proposed snapshot replaces that plan with the delivered module. Only the requested capability is carried forward. Review any additional labels against evidence. Only successful integration adds a consumer pin. Preserve unrelated plans and pins. Reconcile concurrent changes against the latest master and refresh the approved mirrors separately. The CLI writes no registry files.
