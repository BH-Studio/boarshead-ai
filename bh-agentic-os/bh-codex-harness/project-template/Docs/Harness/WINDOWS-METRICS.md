# Windows load comparison

Use [windows_metrics.py](../../Tools/BH/windows_metrics.py) for a packaged, instrumented release build on identified Windows hardware. Bind three separate K13 observations checks at 1, 5 and 20 visible hulls. Use the same build, route, content, quality, seed and machine. Treat 40 as an optional stress check with `stress=True`. Keep physical latency measurements separate under [native_client.timings](../../Tools/BH/native_client.py).

## Capture one load

The protected game adapter verifies the actual GPU, driver, active Direct3D 12 backend, build inventory, fixed simulation rate and counters. Confirm hardware independently with graphics diagnostics. Keep the window visible at 1920 × 1080. Use one monotonic clock and capture the warm-up start, run the route for at least 30 seconds, then collect three distinct 120-second runs without overlap.

Pin an expected profile with these exact fields. Each run must report its independently measured profile.

- `build` and `content` are lowercase SHA-256 digests. Match `build` to the K13 build challenge.
- `os`, `gpu`, `driver`, `backend` (`direct3d12`), `resolution` (`[1920,1080]`), `quality`, `route`, integer `seed` and positive `stall_us` identify the machine, workload and chosen stall threshold.
- `rendered`, `simulated`, `connected` and `human` count visible hulls, simulated ships, connected clients and actual pilots independently. For the 20-hull budget, run 20 simulated ships and include active sweep work.

Return a UTF-8 JSON report with `version` 1, `warmup_start_us` and `runs`. Each run contains `index` (0–2), absolute `start_us`, `profile`, `hardware_accelerated` (true), `frames` and `steps`. Use integer counters and microseconds. Number each series from zero and preserve every row.

| Series | Ordered row |
| --- | --- |
| frames | `[index, elapsed_us, cpu_us, gpu_us, process_memory_kib, rendered, missed]` for each presentation through the first at or beyond 120 seconds. Elapsed time is cumulative from run start. Count missed frames since the previous presentation. |
| steps | `[index, flight_us, simulated, sweep_count, connected, human]` for all 7,200 fixed steps. Include sweeps in flight time. |

## Evaluate and publish

Use a trusted adapter that checks the actual player, preserves the original bytes and supplies a fresh measured receipt after cleanup. Pin the expected profile and budgets outside the report. For a 20-ship trial the following illustrative limits use a 60 fps frame interval and flight budgets of 2 ms p95 and 4 ms p99.

~~~python
from copy import deepcopy
import targets, windows_metrics

request = targets.challenge(build, "windows-client", ["frame-times", "gpu-times", "flight-sweeps"])
if request["target"] != "native" or request["build"] != profile["build"]:
    raise ValueError("wrong benchmark binding")
raw, receipt = run_owned_benchmark(deepcopy(request))
outcome = windows_metrics.assess(raw, profile=profile,
    limits={"frame_us_p95": 16667, "flight_us_p95": 2000, "flight_us_p99": 4000})
code = targets.publish(request, receipt, build, raw, outcome)
~~~

Require all three observations, for example `load-20-run-1`, `load-20-run-2`, `load-20-run-3`. Stress uses `stress-40-run-1` through `stress-40-run-3`. Declare [report.dat and measurement.json](TARGETS.md), allow sufficient runner time and keep raw data private. Apply the frame p95 budget to every load and both flight budgets to every 20-ship simulation. Additional limits can use p95 or p99 on frame, CPU, GPU and flight times, or `memory_peak_kib`, `missed` and `stalls`. Each run passes independently. Check that an intentionally exceeded budget fails only its affected runs, then repeat the clean workload. Missing hardware, incomplete windows, disabled sweeps and unsupported instrumentation leave the claim unverified.
