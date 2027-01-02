# Data contracts and invariants

[bh.schema.json](bh.schema.json) is a Draft 2020-12 collection of named definitions. Select the relevant entry under $defs when using a general validator. The installed dispatcher validates strict required fields and disallows unknown properties with a standard-library subset. The ChatGPT K13 file selects milestone and carries the same transitive definitions. The two agent output schemas are isolated for structured CLI replies.

| Record | Owner and use |
| --- | --- |
| project | Producer sets project identity, synthetic status, remote name, protection, targets, budgets and review floor |
| module, catalog | Accepted inventory, layer, roots, version, capability keys, public contract, consumers and demonstrated targets |
| placement | Proposed action, responsibility, evidence, portability and policy split |
| milestone | Complete approved inbound record including knowledge, criteria, checks, units and design approval |
| local, binding | Ignored machine-local reviewed executable path, digest, arguments, timeout and pinned inputs |
| state, decision | Phase and event trail, exact subject and cited human authorization |
| result, receipt | Fresh run, check outcomes, expected and observed tokens, exit, duration and artifact digests |
| worker, verdict | Structured implementation response and separate assessment |
| change | Proposed design change with no authority to edit the original revision |
| report | Portable implementation facts, criterion status, evidence references, limitations and next action |

## Identity and version

The 1.6.1.6 distribution retains the 1.0.0 record format. The strict field set, game project ID and synthetic flag distinguish it from other tools. Unknown keys and different versions stop processing. Do not reuse Unity runtime files. Migrate deliberately in a disposable copy, compare all fields and archive the old checkpoint. Contract changes require synchronized updates to the installed schema, K13 subset, agent schemas, examples and negative tests.

The session plan covers the immutable package, exact base commit, named branch, Git-visible baseline, game configuration, binding digest and version. A candidate covers file paths, file bytes and executable modes in the working inventory. Generated returns are separately tracked. Local state, ignored build products and external services are outside this identity. Preserve the same local checkout, line endings and tool pins for execution. Explicit reconciliation permits one directly descended return commit with the same candidate and managed output bytes.

The verification receipt carries subject, profile, results and local artifact hashes. The review links the candidate and final receipt. Human acceptance links the candidate, assessment and actual human observations. Digests use SHA-256. Canonical JSON hashing uses sorted keys, compact separators, UTF-8, no BOM and unescaped Unicode. Raw file hashes cover bytes. Release payload digests normalize CRLF to LF. Git object IDs are distinct from all three.

## Autonomous decision records

A [private handoff](../project-template/Docs/Harness/AUTONOMY.md) carries the reviewed inputs, grant scope, repository, branch, base, manifest, policy and originating decision alongside K13. The trusted coordinator compares the digest with the authorized terms. It links actual publication and execution to that same decision. Keep the packet and execution journal local. An isolated assessment adds structured findings and their dispositions, separate specification and quality conclusions and coordinator-verified provenance. The portable verdict retains the existing schema. No review can supply its own authorization.

## Progress and recovery

| Phase | Permitted next work |
| --- | --- |
| PLANNED | Inspect the frozen scope and approve the exact digest or cancel |
| APPROVED | Begin, run auto, pause or return a conflict |
| EXECUTING | Check current scope, verify a unit, diagnose, pause or propose a change |
| VERIFYING | Wait for a result, or resume after inspecting an interruption |
| FAILED | Return evidence or attempt a bounded repair |
| BLOCKED | Return evidence, archive and resolve in ChatGPT |
| PAUSED | Inspect the checkpoint, return it or resume with a cited decision |
| REVIEW | Inspect the final run and request an assessment |
| READY_FOR_HUMAN_REVIEW | Inspect the local return. Publish only with separate permission and obtain producer disposition. |
| ACCEPTED | Export acceptance, reconcile, adopt the catalog or archive |
| CANCELLED | Archive without deleting user work |

A profile-only run never advances. All required checks run again over the final candidate. A repeated failure fingerprint or exhausted repair allowance blocks progression. The wall clock includes idle time between commands. For legacy plans, a recorded resume renews the clock without restoring repairs. Autonomous retries keep their cumulative limits and usage. Missing human observations block acceptance. Advisory and independent review are deliberately separate claims.

## What must remain local

Never commit .bh/local.json, .bh/runtime, .bh/install or .bh/scratch. The active state and log folders can contain paths, process output and sensitive details. A return contains selected expected/observed tokens, evidence hashes, worker summaries, review text, decision references and proposals. Inspect it for accidental disclosure before publication. The State pointer inventories the latest return. Older snapshots remain in Git history.

## Nakama design extension

When the Architecture area includes a page named NakamaIntegration, the installed [validator](../project-template/Tools/BH/nakama_contract.py) parses its text as the strict nakama/1 object defined by [K14](../chatgpt-project/Knowledge/K14_NAKAMA_MULTIPLAYER.md). This opt-in check runs on validate, import and plan. The outer K13 record, package digest, approval and evidence mechanics are unchanged. Other knowledge pages do not activate it. An integration claim requires additional positive, negative, human and live environment review beyond the structural gate.

## Execution policy and telemetry in 1.2

The approved local plan digest includes the resolved execution policy. The game, K13, knowledge, receipt and report schemas remain at 1.0.0. Complete or archive an active run before upgrading. Local usage records are separate from acceptance evidence. The Markdown return records mode and effective review policy. The machine-readable report and all required test and approval gates retain their existing contract. Keep event streams and the local usage ledger private.

A call reserves a slot before the process starts. Each record links an ID, role, unit, requested model, effort, start, duration, status and available event counters. A pending record blocks another launch. Changes to budgets or model requests require a new plan. See the [usage guide](../project-template/Docs/Harness/USAGE.md).

## Security policy and evidence in 1.4

The [optional game policy](../project-template/Docs/Harness/SECURITY.md) uses security/1. The [evidence declaration](../project-template/Docs/Harness/EVIDENCE.md) and [runner lifecycle](../project-template/Docs/Harness/RUNNERS.md) use integer version 1. They are reviewed input files outside K13. Existing input pins bind their hashes into the plan. Use the local receipt as the authoritative index. Export replaces artifact paths with numbered references in receipt order while retaining their SHA-256 digests. Do not interpret a portable reference as a local path. A remote pointer check establishes consistency of the committed return only. Review and acceptance require the original private evidence.
