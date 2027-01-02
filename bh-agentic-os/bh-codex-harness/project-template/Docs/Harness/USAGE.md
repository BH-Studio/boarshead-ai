# Execution modes and usage · 1.6.1.6

A plan controls how much automatic Codex work the coordinator may start. Verification runners still check the approved behavior. Every mode requires all approved checks and a recorded review. Autonomous engineering closes after verification and local return. Producer acceptance is optional and separate. Use [Operations](OPERATIONS.md) for setup, approvals, manual work and publication.

## Autonomous profiles for handoff and run

Use [the autonomous procedure](AUTONOMY.md) for **new** milestones with explicit permission to execute. Freeze the selected routes and ceilings beside K13. The tables below distinguish these profiles from the existing `plan` and `auto` commands. Check current installation, local model support, account access and the actual policy before launch.

| Mode | Implementation | Correction | Separate reviewer | Repairs | One-unit launches | Total time | Per launch |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Economy | Sol Medium | Sol High | Sol High | 1 | 4 | 60 min | 20 min |
| Standard | Sol High | Astra High | Astra High | 2 | 6 | 120 min | 30 min |
| Enhanced | Astra High | Astra Extra High | Astra Extra High | 3 | 8 | 240 min | 45 min |
| Release | Astra Extra High | Astra Max | Astra Max | 3 | 8 | 360 min | 60 min |

Sol means `gpt-6.2-sol`. Astra means `gpt-6.3-astra`. Extra High is `xhigh`. Use Standard speed. Enhanced suits input recovery, flight dynamics, shared interfaces and multiplayer authority. Its single conditional Max correction must be included in the original terms. It is reserved for a new reproducible cross-system failure after an Extra High fix. Use `--no-max` when excluding it. No extra rounds come with escalation. Failed access cannot justify a downgrade.

**Size the entire run.** An initial writer and clean review cost two launches for one unit. Every full repair and review pair costs two more. A two-unit Enhanced plan with three whole-candidate repair rounds can require (2 + 1) × (3 + 1) = 12 launches. In general use (units + 1) × (rounds + 1). Reserve enough for remaining workers and the required reviewer. Test failures and review findings draw on the same correction budget. Unused calls cannot override exhausted time or repairs. A launch cannot exceed the shortest of its role limit, binding timeout and remaining overall time. Wall time and call capacity are separate constraints. Eight 45-minute calls do not fit a four-hour deadline.

**Count only the permitted review.** An isolated, read-only machine assessment needs explicit authorization and verified separation. It can share model blind spots. Keep required external or human engineering assessments outstanding until supplied. A producer playtest remains separate. A clean final review ends spending. A repeat failure, no progress, scope dispute or missing proof stops automation.

### Weekly allowance and local tokens

Before a new launch, use the applicable weekly window and reset when available. Warn at or below **25% remaining**. Pause before spending another call at or below **5% remaining**. Preserve progress and finish permitted local checks. With `--reserve strict`, missing reliable data also pauses the run. Only an explicitly approved `--reserve local` allows local ceilings alone when the reading is unavailable. The fallback never overrides a known low balance.

Raw tokens and the weekly allowance measure different things. Keep a token cap optional. An in-flight call and concurrent account activity can cross a threshold before the next check. These limits cannot guarantee zero credit consumption. Never buy credits, change billing or switch to an API key. Installer probes and manually launched sessions fall outside the plan's local token total.

During foreground execution inspect `python -B Tools/BH/bh.py progress` without taking the writer lock. Follow [the recovery instructions](AUTONOMY.md) for the same decision after a pause. Never clear the call history, replace pins or grant extra time to recover a run.

## Choose the smallest suitable mode

The following defaults are for the **supervised and legacy** `plan` path. Use the autonomous table above for `handoff` and `run`.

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

For independent work, consider reserving the review for the actual separate assessor. An optional Codex advisory opinion adds a call and cannot satisfy the independent requirement. In an advisory plan, a passing verdict with no findings may advance to producer review. A mode alone grants no publication authority. Only an approved handoff may be committed and pushed under the autonomous procedure.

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

The token limit belongs to one execution plan. The same number of raw tokens can consume different amounts of a subscription depending on the model, speed and cache use. The local token meter excludes separate ChatGPT design sessions and cannot convert tokens to credits. Autonomous weekly checks use a separate account reading. Check the [account usage dashboard](https://chatgpt.com/codex/settings/usage) for that broader picture.

## When automation stops

Use the following manual steps for legacy plans. For an autonomous handoff follow [the recorded run](AUTONOMY.md). Never bypass an unresolved check by switching workflows.

Warnings occur as measured tokens cross **70%, 85% and 95%** of the configured token budget. Limits are checked **between launches**. A running call can cross several thresholds or exceed the limit. A lower call cap can bound the number of launches, but cannot cap one process's token use.

1. Run `status`, `usage` and `check` from the installed game root. Inspect current files and remaining obligations. Use the phase and next action to decide how to proceed. A cap limits future automation. It does not undo work already performed.
2. If a token-capped plan has incomplete telemetry, further launches stop. A partial total represents known tokens only. Inspect the private logs and CLI compatibility. Avoid interpreting unknown counts as zero. Without a token cap, the call limit still applies if configured.
3. In `EXECUTING`, inspect the current unit, finish it manually and run `verify`. Continue with remaining approved units and final verification. In `REVIEW`, supply a verdict through `review`, with separate attestation where required. Follow [phase-specific recovery](OPERATIONS.md#recovery) for a failed, blocked or interrupted run.
4. If more automation is needed, preserve evidence, local changes and the decision trail. Cancel and archive unfinished work or archive a blocked plan. Reconcile the baseline and any scope changes with the producer. Prepare a clean checkout, plan again with the revised limits and obtain approval for the new digest. Do not edit active state or clear history to reset a limit.
