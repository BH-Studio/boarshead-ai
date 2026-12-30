# Provenance and engineering decisions

## Studio sources

The review baseline is [BH-Studio/boarshead-ai at d3abe95](https://github.com/BH-Studio/boarshead-ai/tree/d3abe9556c348a91d725d55a6572a5dd38c08208). References are pinned for repeatable review.

- [BH Game Design Director](https://github.com/BH-Studio/boarshead-ai/tree/d3abe9556c348a91d725d55a6572a5dd38c08208/BH-Game-Design-Director) supplies the routing lenses, K01–K10 methods and 33 baseline acceptance probes. The relevant production knowledge was carried forward, with line ending normalization. This distribution supplies its own Project instructions and compiler.
- [BH Unity Harness](https://github.com/BH-Studio/boarshead-ai/tree/d3abe9556c348a91d725d55a6572a5dd38c08208/BH-Unity-Harness) informs installation discipline, delivery, operator recovery, scoped writes and independent validation. K11 carries forward generalized delivery lessons. No Unity runtime, editor bridge, project-specific assets or old state formats are installed.
- [BH Agentic OS](https://github.com/BH-Studio/boarshead-ai/tree/d3abe9556c348a91d725d55a6572a5dd38c08208/bh-agentic-os) informs role routing, context continuity, mentorship feedback and the workflow division between design, delivery and acceptance. Existing material stays in place.
- The BH Standard Harness Repository Build Prompt v1.1 informed the producer experience, manifest, installation, rollback, rejection tests, evidence record and limitations. The Unified Procedural Gameplay Framework informed the independent [reuse exercise](../examples/CLASSIFICATION.md). Platform decisions informed the [host and server boundaries](../architecture/BOUNDARIES.md). Private conversations, original project material and game-specific names are excluded from the distribution.

## Pstack

Lauren Tan's [upstream Pstack](https://github.com/cursor/plugins/tree/2fe20ae5594afb9531310e2757d2b9b07d931124/pstack) was reviewed at version 0.15.51, subtree defc4895e1ba72b7192d051a9560ee9d0c6ad363. The [studio Codex research snapshot](https://github.com/BH-Studio/boarshead-ai/tree/d3abe9556c348a91d725d55a6572a5dd38c08208/bh-agentic-os/Research/pstack-codex-main) references the upstream pin 69cc6836c79e0fe9ec02748f638d76b2caf0f554. The same source subtree is represented in the reviewed material. Keep the [MIT license](../licenses/PSTACK-LICENSE.txt) and [notice](../licenses/PSTACK-NOTICE.txt).

The [82-entry map](PSTACK-MAP.md) records which practices inform routing, testing, evidence, review, pause, recovery and improvement. The implementation uses a local coordinator and studio-specific roles. It avoids upstream global setup, model pins, unsupported editor conveniences and open-ended approval bypasses. No performance equivalence with another developer's results is implied.

## Public technical references

- [OpenAI harness engineering](https://openai.com/index/harness-engineering/) informed short local instructions, repository context, mechanical verification and feedback loops.
- [Evaluating skills](https://developers.openai.com/blog/eval-skills/) informed task-level fixtures, negative controls, assertions and separating observed behavior from plausible output.
- [Codex skills](https://developers.openai.com/codex/skills/) and [subagents](https://developers.openai.com/codex/subagents/) inform .agents/skills and .codex/agents. Host support is a deployment check.
- [Codex non-interactive operation](https://developers.openai.com/codex/noninteractive/) informs the optional CLI transport and structured final outputs. Check installed flags, authentication and sandbox before use.
- [GitHub in ChatGPT](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt) informs the separate publication path. A repository reader alone cannot be assumed to be a writer.

When updating the distribution, recheck upstream behavior and licenses, diff the policy, rerun fixture and live compatibility checks, refresh provenance and publish a new reviewed version. Never auto-install upstream changes during a game run.

## Nakama multiplayer

The [Nakama source review](NAKAMA.md) records official documentation, SDK and server snapshots and their use in the 1.1.0 extension.

## 1.2 execution controls

The release uses [noninteractive JSON events](https://learn.chatgpt.com/docs/non-interactive-mode) for local turn accounting and keeps the structured reply separate. Check the [model catalog](https://learn.chatgpt.com/docs/models) and [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) against the operator's actual CLI. Read instructions selectively using [skill discovery](https://learn.chatgpt.com/docs/build-skills). Compare local counts with the [account dashboard](https://chatgpt.com/codex/settings/usage) when planning. No pricing or account limits are hard-coded. The [roadmap](../ROADMAP.md) lists proposed research and integration work.

## 1.2.1 installer compatibility

The [Codex release notes](https://learn.chatgpt.com/docs/changelog) identify CLI 0.171.0 as the release that added GPT-6.2 Sol to the local catalog. BH chose that release as its minimum. The installer also verifies the [model ID](https://learn.chatgpt.com/docs/models), reasoning support and login on the actual executable. A bundled catalog cannot confirm service access. The optional probe checks a medium-effort request and its [completion event](https://learn.chatgpt.com/docs/non-interactive-mode). It does not verify every effort level remotely.

## 1.3.0 engineering quality and playtesting

The studio's December 29 review of [Genex Desktop 0.2.18](https://github.com/genex-games/genex-desktop/tree/6ea8aef128eb229c178b625b153f3914f67e0484) and [BH 1.2.1](https://github.com/BH-Studio/boarshead-ai/tree/cbbf0cad3995c5a06b00db05c300f58072670293/bh-agentic-os/bh-codex-harness) informed the input, state and frame comparisons. The [browser fixture](../examples/playtest/README.md) adapts the studio's synthetic playtest kit with an embedded WASM step and fire module, independently reset cooldown controls, approved synthetic K13 plans and a separate audit. It uses no Genex runtime. The [pinned Three.js distribution](https://github.com/BH-Studio/boarshead-ai/tree/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.3.0) retains its upstream MIT notice.

The review question about a surviving error follows the Pstack Interrogate approach. Distinguishing specification from implementation quality follows the Superpowers review pattern. The requirement map and risk prompts adapt the BMAD Test Architecture approach. These are locally authored prompts and code. There is no new skill installation, agent framework or provider dependency.

## 1.4.0 security and evidence

The [test plan](../evaluations/SECURITY-1.4.md) uses the studio's synthetic SQLite ledger and the existing Three.js pilot. Observations and limitations are recorded in [release assurance](../review/VERIFICATION.md). No third-party scanner, vulnerability database or hosted review runs in the default workflow.

For a narrowly scoped specialist review, give an independent reviewer a specific authority or persistence question, the approved policy, relevant diff and redacted results. Require a reproduced observation and retest for each material finding. Keep the review separate when it needs broader repository access, external services, private captures or additional paid model calls. Record scope, data handling, elapsed time and cost before deciding whether to adopt a tool. A routine extra review was deferred because no comparative accuracy or token evidence is available.

## 1.5.0 · Engine result formats

- [NUnit result XML](https://docs.nunit.org/articles/nunit/technical-notes/usage/Test-Result-XML-Format.html) and [Unity Test Framework callbacks](https://docs.unity3d.com/kr/Packages/com.unity.test-framework%402.0/api/UnityEditor.TestTools.html) inform exact case names and status handling.
- Epic's [test result](https://dev.epicgames.com/documentation/unreal-engine/API/Developer/AutomationController/FAutomatedTestResult) and [pass totals](https://dev.epicgames.com/documentation/unreal-engine/API/Developer/AutomationController/FAutomatedTestPassResults) inform the Automation JSON subset.
- BH ships strict local report contracts and original disposable fixtures. Check actual exported fields for the selected engine version before enabling a production adapter. No engine source or SDK is bundled.

## 1.5.1 · Nakama transport

- Heroic Labs [API routes](https://github.com/heroiclabs/nakama/blob/v3.37.0/apigrpc/apigrpc.proto), [custom authentication](https://github.com/heroiclabs/nakama/blob/v3.37.0/server/api_authenticate.go) and [self-service account management](https://github.com/heroiclabs/nakama/blob/v3.37.0/server/api_account.go) inform identity checks and cleanup.
- The Nakama [socket handler](https://github.com/heroiclabs/nakama/blob/v3.37.0/server/socket_ws.go) and [match routing](https://github.com/heroiclabs/nakama/blob/v3.37.0/server/pipeline_match.go) inform the bearer handshake and relayed exchange. The optional client uses [websockets 16.0](https://websockets.readthedocs.io/en/16.0/reference/sync/client.html).
- This check uses a temporary client dependency. No server executable, account settings or SDK is distributed with the game overlay.
