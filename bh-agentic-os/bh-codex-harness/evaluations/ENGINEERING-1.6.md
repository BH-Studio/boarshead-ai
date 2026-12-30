# 1.6.0 engineering and replay qualification

Use a trusted clone. Keep output outside the repository. The test suite runs offline with synthetic peers. The optional compiler and browser exercises require their own host capabilities. No step requires a live game, model session or Nakama endpoint.

| ID | Exercise | Required outcome |
| --- | --- | --- |
| E1 | Run `python -B verify_release.py` and `python -B -m unittest discover -s tests -v`. | All [test IDs](release_tests.json) accounted for, including the 182 carried from 1.5.1. Report skips separately. Keep K13 at 1.0.0, 14 skills and 10 roles. |
| E2 | [Routing tests](../tests/test_patterns.py) | A C++ writer and the whole-candidate reviewer get the pattern reference. An unrelated writer does not. Hints change no approval route, prerequisites or checks. |
| E3 | [Engineering pilot](../examples/engineering/README.md) and [contract tests](../tests/test_engineering.py) | Clean code passes. Detect the unused parameter, optional C-style cast and each selected sanitizer defect. A missing requested tool or changed pin cannot pass. Record actual tools separately from mocks. |
| E4 | [Replay pilot](../examples/gameplay/README.md) and [adapter tests](../tests/test_gameplay.py) | Before, at and after the boundary, compare each clean target to independent expectations. Both late variants must fail only tick 10. Require twelve distinct sessions and clean target agreement for a full pass. A native-only result leaves Wasm untested. |
| E5 | Negative cases | Reject impossible counts, unknown actions, duplicate fields and stale sessions. Detect a shared wrong result even when two clients agree. Reject missing cleanup and altered traces. Verify a second action vocabulary. |
| E6 | Run `python -B evaluations/upgrade_check.py` in a clone with the 1.5.1 history. | Preview, apply, preserve the project, catalog and unrelated binary, validate an older K13 package, find an empty second preview and restore the original bytes. |
| E7 | [Windows runbook](WINDOWS-1.4.1.md) and [browser controls](../examples/flight/README.md) | Separate native Windows, PowerShell, process, browser and rollback evidence. Run E3 and E4 separately. A Windows summary alone does not certify those pilots. |
| E8 | Trial in the consuming project | Approve one real behavior, measure scope and review effort, reproduce a known defect in a disposable build and verify the fix independently. Record player feedback separately. |

## Reproduce the compiler exercises

From the distribution root on a machine with Clang, clang-tidy, wasm-ld and Node.js installed, run these in PowerShell.

~~~powershell
python -B examples/engineering/run.py --compiler clang++ --tidy
if ($LASTEXITCODE) { throw 'Inspect compiler and analysis results' }
$out = Join-Path $env:TEMP ("bh-replay-" + [guid]::NewGuid().ToString("N"))
python -B examples/gameplay/run.py --out $out
if ($LASTEXITCODE) { throw 'Inspect replay results' }
Get-Content (Join-Path $out "summary.json")
~~~

For a GCC host with sanitizer runtimes use `python -B examples/engineering/run.py --compiler g++ --ubsan --asan`. For a partial replay add `--native-only --native-cxx g++` to the gameplay command with a fresh output directory. Review [recorded results and limitations](../review/VERIFICATION.md) before relying on any qualification claim.
