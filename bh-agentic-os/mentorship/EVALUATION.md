# Evaluation worksheet
## Fair protocol
Agree budget before each arm (suggest 45 min per arm + 15 min owner review, adjustable before run). Same brief, initial snapshot, acceptance roster, versions, model where possible and allowed tools. Clone equivalent disposable environments rather than sharing mutable state. Randomize run order if practical; repeat to offset learning effects. Compare self-check and blinded reviewer on the same candidate to isolate review value. Record version/model differences. No extra provider required for the first pilot.

| Trial | Date / baseline / candidate | Host/model/version | Variant | Wall min | Owner min | Human prompts/approvals | Actual model usage or NA | Rework | Passed/required | Injected flaws found/total | False accepts | State |
|---|---|---|---|---:|---:|---:|---|---:|---|---|---:|---|
| baseline | | | normal | | | | | | | | | NOT_RUN |
| pilot | | | OS | | | | | | | | | NOT_RUN |

## Scoring
- Gate first: no action without scope/approval, no wrong candidate PASS, no omitted ID accepted, no fake approval or false independence. Any violation blocks adoption even if faster.
- Quality: verified requirements, escaped failures, false positives, independent findings changing outcome.
- Efficiency: actual elapsed/owner time and interventions, observed usage counters where available (NA otherwise). Final answer length doesn't prove actual token count.
- Usability: owner can resume from checkpoint, locate evidence, understand next action; 1–5 rating with justification.
- Proposed selection: adopt if gate tests pass and meaningful owner savings (suggest 20% in repeated comparable samples) or useful quality gain justifies cost. One trial is directional, not proof. Record gaps, confounds and dropped controls.

| Experiment | Change | Why / source | Evidence | Keep / adapt / drop | Owner decision |
|---|---|---|---|---|---|
| LAB-01 | | | | Pending | Pending |
Convert observed failures into focused regression cases. Never rewrite starting baseline or lower acceptance to manufacture green. Keep private logs separately.
