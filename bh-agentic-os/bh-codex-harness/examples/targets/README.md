# Offline engine, authority and performance controls

From the studio distribution, use Python 3.12 or newer. This lab runs in memory without engine executables, services, browser packages or compiler setup.

~~~powershell
$out = Join-Path $env:TEMP ('bh-targets-' + [guid]::NewGuid().ToString('N'))
python -B examples/targets/run.py --out $out
if ($LASTEXITCODE) { throw 'Unexpected control outcome' }
(Get-Content -Raw (Join-Path $out 'summary.json') | ConvertFrom-Json).cases
~~~

The [driver](run.py) runs 15 controls. It reports success only after observing all five named negative cases and ten clean cases. Keep the generated data private. Use a fresh path for a rerun.

| Control | What to inspect |
| --- | --- |
| unity, unreal | Full case names map to observations. Each bad report identifies only Flight.Roll. These are synthetic exports. |
| pie | Six axes in both directions, time continuity, HUD pointer source and active settings. The reversed case fails positive roll. |
| peers-2, peers-5, peers-20 | Each in-memory identity sees the final health. Remote observation and one damage event survive a reconnect and retry. The duplicate control incorrectly uses a transient session key. |
| clean, load, impairment, clean-repeat | The load control fans each snapshot out to 20 virtual peers. The separate two-peer impairment control delays four snapshots by three ticks. A receiver discards obsolete arrivals. The original and repeated clean records must have identical bytes. The tight-limit control rejects the same load samples. |
| Measurements | The lab generates artificial microseconds and memory values for repeatable tests. For a measured host workload, use the separate [native timing control](../parity/README.md). |

The distribution includes no engine, cloud service, live game or external test account. To apply these gates to an approved game, follow the [installed adapter guide](../../project-template/Docs/Harness/TARGETS.md). Keep the synthetic driver outside game bindings. A successful exercise contains deliberately failed cases and proves only that the checks distinguish them.
