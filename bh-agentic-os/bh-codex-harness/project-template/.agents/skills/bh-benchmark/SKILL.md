---
name: bh-benchmark
description: Verify an approved performance budget with repeatable representative measurements.
---

# Benchmark

Follow AGENTS.md. Nested sessions use Docs/Harness/WORKER.md. Coordinators use Docs/Harness/OPERATIONS.md.

Read approved target, build mode and percentile budget. Hold workload, seed, machine, warmup and sample count fixed across baseline and candidate. Record full distributions locally and emit bounded observations only after numeric comparison. Investigate noise, tail latency, memory and allocation tradeoffs. If the target is absent or the baseline is incomparable, report the missing evidence. Do not generalize to platforms that were never run.
