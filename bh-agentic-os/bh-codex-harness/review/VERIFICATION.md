# Release assurance for 1.0.0

The release is a harness distribution. It supplies no gameplay code, production server or engine plugin.

## Automated exercise

The local integration suite ran under Windows with Python 3.12.14, Git 2.56 and PowerShell 7.7. All test repositories were disposable. The final recorded run discovered 21 tests, with 20 passing, one environment skip and zero failures or errors. Use the following commands at the distribution root.

~~~powershell
python -B verify_release.py
python -B -m unittest discover -s tests -v
~~~

| Area | Result and interpretation |
| --- | --- |
| Installation | Preview, confirmation token, changed preview, idempotence, collision rejection, preservation of changed files and rollback passed |
| Distribution | Installed inventory, role metadata, skill names, schema consistency and K13 definitions checked |
| Package and placement | Malformed records, duplicate keys, project mismatch, protected roots, policy leakage, invalid dependencies, ownership, read-only reuse, incomplete promotion and check coverage exercised |
| Operator controls | Wrong plan, missing approval, mutable intake, missing binding, scope change and frozen binding drift rejected |
| Verification | Real subprocess exit, timeout, exact line matching, prerequisite blocking, invalid JUnit, zero cases, bad observations, stale candidate and changed artifacts exercised |
| Full manual path | Two marker units, optional fast diagnostic, pause, resume, fresh closure, verdict, return, Git commit reconciliation, committed bundle check, human observation requirement, acceptance and catalog adoption passed |
| Automated protocol | A deterministic Python simulator exercised two worker invocations and a separate read-only review. Independent review policy still required a separate attestation |
| Failure handling | An identical second failure stopped repair. The blocked return was generated |
| PowerShell | The installed launcher propagated successful and failing Python command status. A separate PowerShell walkthrough ran the installer and two-unit lab through simulated acceptance and a final subject check |
| Publication | The mocked transport test checked ancestry, requested ref, stale expected head and failed read-back. The separate live local bare-remote test was skipped because Git's MSYS shell could not create its required Windows object in this sandbox |

## Limitations and deployment checks

No actual Codex model session, ChatGPT client setup, live game-repository push by the installed CLI, production credential, CMake or CTest build, C++ execution, Nakama instance, console SDK, Steam packaging, Unity or Unreal integration was exercised. The GitHub publication of this distribution is separate from testing the installed game's Git transport.

The 33 baseline Director tests and the [additional Project probes](../evaluations/ACCEPTANCE.md) are manual evaluation material. The fixture's producer and review data are simulated. Verify a real handoff, controlled model invocation, platform probe, producer review and rollback in the intended environment before increasing autonomy.

The installer checks payload integrity against its release manifest. Pin the distribution commit independently. A person who can rewrite the code and manifest can also change policy. The coordinator checks visible repository content at boundaries. Sandboxing, branch policy, independent identities, protection of credentials, toolchain reproducibility and trust in test assertions remain operator responsibilities.
