# Execution modes and usage · 1.6.1.2

A plan controls how much automatic Codex work the coordinator may start. Verification runners still check the approved behavior. Every mode requires all approved checks, a recorded review and producer acceptance. Use [Operations](OPERATIONS.md) for setup, approvals, manual work and publication.

## Choose the smallest suitable mode

| Mode | Intended use | Worker effort | Optional advisory effort | Review requirement |
| --- | --- | --- | --- | --- |
| `economy` | Small fix or documentation edit with a focused self-check | Low | Medium | Existing project and milestone policy |
| `standard` | Ordinary feature with nearby consumer and regression checks | Medium | Medium | Existing project and milestone policy |
| `enhanced` | Trust boundaries, affected consumers and recovery | Medium | High | Separately attested independent review |
| `release` | Target builds, migrations, rollback and release risks | Medium | High | Separately attested independent review |

With no `--mode`, ordinary work starts in Standard. The planner raises the minimum to Enhanced for a Nakama profile, a framework, server or online placement, or a matching sensitive path. Example path hints include login, networking, storage and rewards. Path matching is a heuristic. Inspect the printed reasons and choose Enhanced when a risk is invisible in the filenames. A release verification profile requires Release mode, and only that profile permits Release mode. A lower explicit mode stops planning.

**Mode and verification profile serve different purposes.** The mode controls Codex effort and the minimum review obligation. The K13 profile and checks specify which evidence must pass. Choosing Economy cannot skip a test or relax independent review.

## Set the limits before approval

Run from the installed game root after importing, committing and binding the required inputs. Use one plan command per milestone. This example assumes two ordinary units and room for one extra call.

~~~powershell
$package = 'Docs/BH/Milestones/M01/r1/package.json'
python -B Tools/BH/bh.py plan $package --max-calls 3 --budget-tokens 100000
~~~

The values illustrate how the controls work. Measure your own baseline before choosing a routine allowance. The producer reviews the resulting plan digest with the effective settings. They stay fixed through approval, pause, resume and repair. To change them, preserve the work and follow the replanning steps below.

| Option to `plan` | Meaning when specified | Default when omitted |
| --- | --- | --- |
| `--mode MODE` | Select an allowed mode from the table above | Standard with automatic escalation |
| `--max-calls N` | Positive integer limit on coordinator-launched Codex processes | Monitor calls only |
| `--budget-tokens N` | Positive integer limit on reported input plus output tokens | Monitor tokens only |
| `--model ID` | Request a specific supported worker model | `gpt-6.2-sol` |
| `--review-model ID` | Request a model for the optional read-only review | Inherit worker model |
| `--effort LEVEL` | Set worker reasoning effort to `low`, `medium` or `high` | Mode default |
| `--review-effort LEVEL` | Set advisory reasoning effort to `low`, `medium` or `high` | Mode default |

The coordinator requests Standard speed and disables automatic delegation for its Codex sessions. Settings apply to this plan only. Check model access, supported effort and the installed CLI before automation. A requested model ID alone does not confirm which model the provider used. No account credentials belong in an option or milestone.

For a low-risk, one-unit fix, reserve one worker call and one optional review. This example makes both model requests explicit and uses the Economy effort defaults.

~~~powershell
python -B Tools/BH/bh.py plan $package --mode economy --model gpt-6.2-sol --effort low --review-model gpt-6.2-sol --review-effort medium --max-calls 2 --budget-tokens 60000
~~~

## Count calls before launching them

Each automatic unit attempt starts one ephemeral Codex process, including a retry after a failed check. A single process can use several model interactions and tools. Local verification and manual coordinator commands do not launch a model themselves. Account separately for any external service used by a custom runner. The call cap and the existing repair and time limits apply together. Spare calls do not grant extra repair attempts.

| Two-unit example | Automatic calls | What happens next |
| --- | --- | --- |
| `auto`, both units pass | 2 | Final checks run and the candidate awaits review. |
| `auto --review`, both units pass | 3 | A read-only advisory session reviews the final candidate. |
| One retry, both units eventually pass, `auto --review` with three calls allowed | 3 | Final checks can run. The optional review has no call left. Submit a separate verdict. |
| Manual implementation and verification | 0 | Review and acceptance still apply. Independently launched tools are outside this meter. |

For independent work, consider reserving the review for the actual separate assessor. An optional Codex advisory opinion adds a call and cannot satisfy the independent requirement. In an advisory plan, a passing verdict with no findings may advance to producer review. No mode grants an automatic release or publication.

## Read the local report

~~~powershell
python -B Tools/BH/bh.py status
python -B Tools/BH/bh.py usage
python -B Tools/BH/bh.py usage --history
$report = python -B Tools/BH/bh.py usage --history --json | ConvertFrom-Json
$report.plans | Select-Object task, phase, archived, synthetic, metered, tokens_per_accepted_unit, stop_reason
~~~

Use `usage --json` for just the active plan. With `--history`, the `plans` array includes the active plan, if present, and local archives. Earlier unmetered records are identified explicitly. Separate synthetic rehearsals from game runs. Reports cover only this checkout's retained coordinator records. Keep `.bh/runtime` private. Export summaries only after checking them for sensitive information.

| JSON field on a metered plan | How to use it |
| --- | --- |
| `policy` | Compare effective mode, escalation reasons, requested models, reasoning efforts, review and limits. |
| `summary` | Inspect calls, repairs, total agent duration in milliseconds, reported input and output, incomplete readings and token warnings. |
| `summary.by_unit` and `summary.by_role` | Locate expensive units and separate worker from advisory spend. The reserved unit key `@review` identifies advisory overhead. |
| `invocations` | Inspect individual attempts, including their role, unit, model request, completion status and reported usage. |
| `tokens_per_accepted_unit` | Divide the plan's measured tokens, including retries and advisory overhead, by its unit count. Available only once accepted with calls and complete totals. Manual effort falls outside this calculation. |
| `stop_reason` | See why further automatic calls are disallowed, even if the final required work already finished. |

The meter reads completion events from the Codex JSON stream. **Raw tokens = input tokens + output tokens.** Cached input is already included in input. Reasoning output is already included in output. For example, 8,000 input tokens including 6,000 cached, plus 2,000 output tokens including 500 reasoning, count as 10,000 raw tokens. A missing optional breakdown can be null while the total is known.

For an accepted two-unit plan with 74,000 worker tokens and 16,000 advisory tokens, the reported average is 45,000 raw tokens per accepted unit. Compare like-sized units and include failed plans separately to avoid hiding retries and abandoned work.

The token limit belongs to one execution plan. The same number of raw tokens can consume different amounts of a subscription depending on the model, speed and cache use. The meter cannot read remaining account limits, convert raw tokens to billed credits or include separate ChatGPT design sessions. Check the [account usage dashboard](https://chatgpt.com/codex/settings/usage) for that broader picture.

## When automation stops

Warnings occur as measured tokens cross **70%, 85% and 95%** of the configured token budget. Limits are checked **between launches**. A running call can cross several thresholds or exceed the limit. A lower call cap can bound the number of launches, but cannot cap one process's token use.

1. Run `status`, `usage` and `check` from the installed game root. Inspect current files and remaining obligations. Use the phase and next action to decide how to proceed. A cap limits future automation. It does not undo work already performed.
2. If a token-capped plan has incomplete telemetry, further launches stop. A partial total represents known tokens only. Inspect the private logs and CLI compatibility. Avoid interpreting unknown counts as zero. Without a token cap, the call limit still applies if configured.
3. In `EXECUTING`, inspect the current unit, finish it manually and run `verify`. Continue with remaining approved units and final verification. In `REVIEW`, supply a verdict through `review`, with separate attestation where required. Follow [phase-specific recovery](OPERATIONS.md#recovery) for a failed, blocked or interrupted run.
4. If more automation is needed, preserve evidence, local changes and the decision trail. Cancel and archive unfinished work or archive a blocked plan. Reconcile the baseline and any scope changes with the producer. Prepare a clean checkout, plan again with the revised limits and obtain approval for the new digest. Do not edit active state or clear history to reset a limit.
