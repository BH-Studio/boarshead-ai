# Rehearse a dedicated Nakama milestone

[package.json](package.json) is a synthetic K13 handoff for a two-player native game. It describes the complete set of declared proof topics for an external C++ server with a Go coordination bridge. Its build names, producer, runner IDs and approvals are fictional. It contains no game, server, real binding, pass receipt or permission to run a service.

Use this exercise to test import, inspect the architecture projection and compare your own coverage against K14. Start in the distribution root. The following PowerShell commands create an isolated empty Git repository in the local temporary directory.

~~~powershell
$lab = Join-Path ([IO.Path]::GetTempPath()) ('bh-nakama-' + [guid]::NewGuid().ToString('N'))
git init -q -b lab $lab
$options = @('--target', $lab, '--project', 'NakamaLab', '--platform', 'native', '--synthetic')
$preview = python -B install.py preview @options | ConvertFrom-Json
$preview.changes
~~~

After reviewing that the target is the empty lab, apply that exact preview. These steps create local records only.

~~~powershell
python -B install.py apply @options --confirm $preview.token
$inbound = (Resolve-Path -LiteralPath 'examples/nakama/package.json').Path
Push-Location -LiteralPath $lab
try {
    python -B Tools/BH/bh.py validate $inbound
    python -B Tools/BH/bh.py import $inbound
    Get-Content -Raw -LiteralPath 'Docs/BH/Architecture/M01/r1/NakamaIntegration.md' | ConvertFrom-Json
} finally {
    Pop-Location
}
~~~

Inspect the generated profile and related knowledge. Expected scope is integration, topology dedicated, provider NakamaOnline, runtime go and 16 mapped topics. The three checks are SignIn, Reserve and Play. Confirm that the raw proof keys map to check IDs and the expected named tokens belong to those checks. This is the end of this exercise. No live test bindings are supplied.

| Unit | Responsibility | Evidence a real game would need |
| --- | --- | --- |
| U1 | Framework session ports, online C++ client and host wiring | Sign-in, socket lifecycle and native binary |
| U2 | Party matchmaker, coordination match, private RPC and C++ seat redemption | Approved runtime, roster membership, allocation and rejection |
| U3 | Gameplay and persistence across the whole session | Two actual clients, authoritative state, reconnect, results, storage, measured load and shutdown |

For a negative exercise change a **copy** of the inbound file. Remove nakama.reconnect from the Play expectations and run validate again. The profile should fail with a missing expectation. Do not change the approved revision in place.

For a real project use [K14](../../chatgpt-project/Knowledge/K14_NAKAMA_MULTIPLAYER.md) and the [Nakama guide](../../project-template/Docs/Harness/NAKAMA.md) to design a fresh milestone against the actual inventory and pinned dependencies. Avoid promoting a fixture by flipping its synthetic flag. The existing [offline lab](../lab/README.md) demonstrates a complete simulated handoff cycle.
