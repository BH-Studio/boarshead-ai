# Disposable security rehearsal

The [operator guide](../../project-template/Docs/Harness/SECURITY.md) describes the approval and coverage rules. This example is synthetic. Never install the example requirements, build the image or reuse the approval or verdict for a game.

From the distribution root, run the isolated tests or just the SQLite exercise.

~~~powershell
python -B -m unittest discover -s tests -p test_security.py -v
python -B examples/security/authority.py
~~~

The fixture checks that Alice cannot claim Bob's reward and that the denial leaves the ledger empty. It then records Alice's own reward, closes the database, retries three times on new connections and checks that exactly one ten-unit entry remains. This tests local transactions and replay behavior. It does not test authentication, concurrency, an actual server or a game build.

## Full coordinator exercise

Start a fresh synthetic Lab using the [offline rehearsal](../lab/README.md). Stop just before its import command, after creating the function and copying the marker probe. Replace the import and binding block with the following commands.

~~~powershell
$security = Join-Path $dist 'examples/security'
New-Item -ItemType Directory -Path Tools/Tests/Security -Force
foreach ($file in 'policy.json','authority.py','requirements.txt','Dockerfile') {
    Copy-Item -LiteralPath (Join-Path $security $file) -Destination Tools/Tests/Security
}
Invoke-LabHarness import (Join-Path $security 'package.json')
Invoke-LabHarness bind ReadMarker $py --input probe.py '--' -B probe.py first
Invoke-LabHarness bind ReadPolicy $py --input probe.py '--' -B probe.py second
Invoke-LabHarness bind Authority $py --input Tools/Tests/Security/authority.py '--' -B Tools/Tests/Security/authority.py
Invoke-LabHarness bind SecurityPolicy $py --input Tools/BH/security.py --input Tools/Tests/Security/policy.json '--' -B Tools/BH/security.py
Invoke-LabHarness security Docs/BH/Milestones/M01/r1/package.json
~~~

Expect all five risks, required checks Authority and SecurityPolicy and package readiness. Continue with the lab's inspection, setup commit, planning, approval and marker steps. The second unit runs the ledger check and then the policy. After final verification, inspect all four results. For synthetic review use the [five-criterion verdict](verdict.json) here instead of the lab verdict. Use the lab's human observations for Inspect.

The regression suite tests an unpinned requirement and then restores the exact pin. Expect DEP-PIN and a nonzero exit on the first run, followed by security-policy-pass on fresh evidence. It also checks redaction and deliberately incorrect synthetic ledger behavior. The producer-protected files are never edited during an active milestone.
