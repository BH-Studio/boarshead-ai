# Flight assist and drift · System Feature Specification

**FlightAssist · r1 · DRAFT · 2026-12-31**  
Worked research example for a hypothetical 3D space combat game. No studio game, feature or implementation decision has been approved.

## 1. Producer brief

**Let pilots turn to face a pursuer while continuing along their original path.** When they stop turning, help them steady the ship. Show where they are actually traveling. Give them an easy way to return to assisted flight.

The bet is that a pilot can enjoy sliding past an opponent without also having to arrest every spin manually. The strongest objection is that automatic stabilization could take away a skill experienced pilots value. Compare a short assisted drift with a fully manual alternative on the same flyby.

| Choice for review | Recommendation | What changes if you disagree |
| --- | --- | --- |
| What happens when the pilot lets go of turn input during a drift? | Test rotation slowing while travel continues. | Manual counter-rotation adds another skill and increases recovery demands. |
| How does the pilot exit drift? | Start with hold and release. Test an equivalent toggle with a clear cancel action. | A toggle reduces sustained input but can leave a pilot in the wrong mode. |
| How much information appears? | Distinguish travel direction from aim, including when travel is off-screen. | A cleaner screen risks hiding the path through obstacles. |

## 2. Scope and experience

**Example brief** — Research flight assist and drift for approachable dogfighting. Use *Elite Dangerous* as the named comparison. Explore stabilizing rotation separately from motion.

**Working assumptions** — A single pilot flies in open space with keyboard and mouse or a gamepad. The ship can turn independently from thrust. Motion is observable relative to fixed landmarks. A manual comparison condition is possible. All of these are proposals for the exercise.

**A typical pass** — Accelerate toward a gap. Stop thrusting and engage drift. Turn across the path to track a target. Release the turn control. The nose steadies while the travel cue stays on the gap. End drift and correct course. If the cue leaves the view, the pilot can still tell which way the ship is traveling. If an input is interrupted, assisted control returns without any jump in position.

**Scope map** — F01 covers assisted recovery, F02 the sliding turn, F03 orientation and F04 input choice. F05 records the alternative of sustained manual flight. F06 excludes autopilot. Base thrust, weapon aim, collisions, boost, networking and damage are neighboring concerns. This is a narrow study of control assists.

## 3. Evidence and alternatives

### Which tools teach us the most?

Five product families were examined in this focused comparison. Three directly address spacecraft flight, one provides a contrasting control model and one is a visual pack. Ranked by closeness to the maneuver, then specificity of documentation, breadth and currency. Public sales rank was unavailable. The two visible Fab averages have small counts and carried little weight.

| Fit | Product and evidence | Useful lesson and limit |
| --- | --- | --- |
| 1 | Sci-Fi Ship Controller 2 · SCSM · Unity [A01, A02] | Separates rotational slowing, correction of lateral movement and braking. Provides a way to reason about each assist. The manual covers 2.0.7 and the listing shows 2.0.8. |
| 2 | Prototype Spaceship · Triple Cat Nine Studio · Fab [A03, A04] | Advertises continuing linear motion and documents separate translation and rotation inputs. Closer to the coast we want than a generic speed lock. Manual damping behavior remains unclear. Fab showed 5.0 from 3 ratings. |
| 3 | Arghanion’s Space Ship Flight System · Arghanion’s Puzzlebox · Fab [A05] | Advertises separate coasting and braking rates, reticle steering, speed lock and brake effects. Strong feedback reference. Speed lock alone cannot establish free drift. Fab showed 5.0 from 7 ratings. |
| Contrast | HoverDrive · Alpha-XP · Fab [A06] | Its flight mode brakes released axes and levels the craft. Useful for recovery, with no demonstrated need for a long slide. Its driving drift refers to lateral grip. |
| Excluded | Perseus Class Battlecruiser Spaceship · MSGDI · Fab [A07] | Modular maneuvering thruster models. The listing did not establish a working player flight controller. |

**Feature comparison** — D means documented by the vendor. V means seller claim on the listing. A question mark means the inspected material leaves the point open. No asset was run.

| Product | Motion after release | Rotation assistance | Feedback or orientation |
| --- | --- | --- | --- |
| SCSM [A01, A02] | D · separate lateral correction and braking strengths | D · independent rotational assist | D · camera can follow movement or facing with low-speed fallback |
| Prototype [A03, A04] | V · continued translation | ? · rotation inputs documented, assist unknown | D · engine effects respond to input |
| Arghanion [A05] | V · separate coasting and braking rates | ? · aim steering advertised | V · speed, throttle and braking jets |
| HoverDrive [A06] | V · released axes brake in flight | V · auto-level | V · speed and mode available to displays |

A camera that can follow the flight path, a gauge showing speed and a cue that distinguishes aim from travel solve different problems. None of the inspected descriptions establishes that the proposed cue is easy to read in combat. F03 needs a human test.

### How the named game works

The *Elite Dangerous* v2.40 guide describes thrusters providing automatic counterthrust. A pilot can switch assistance off, rotate while traveling in the original direction and release the pitch input. The rotation can continue. The pilot applies opposing pitch to stop the rotation or re-engages assistance [G01]. This gives the pilot control over orientation at the cost of more correction work.

This is a documented historical player-facing rule. The current build, exact tuning, physics solver, controller response and online implementation were not verified. Our proposal keeps rotational help during a slide. That distinction is an original hypothesis.

### Where players agree and disagree

The sample covers five selected accounts in four English discussions, two on Steam and two on Reddit. Two came from the same thread. We selected specific experiences of turning, aiming, learning and recovery, including a counterexample. These accounts tell us what to test. They cannot estimate how common any preference is.

| Theme | Evidence and limits | Consequence |
| --- | --- | --- |
| T01 · Tactical control is valuable, but preferences differ | One pilot switches assistance off to slide and on to aim [P01]. A second in the same thread reports almost entirely manual flight [P02]. A third values relaxed assisted play as well as direct control [P03]. | Compare F02 with a manual condition. Do not assume a mandatory hybrid suits experts. |
| T02 · Regaining control can be difficult | One pilot struggled to read the travel direction near a station [P03]. Another described oscillation and difficult corrections around asteroids [P04]. Different symptoms, inputs and settings could have different causes. | Test F01 recovery separately from F03 readability. Avoid attributing every error to drift physics. |
| T03 · Hidden limits can undermine an otherwise enjoyable maneuver | One pilot liked unassisted flight yet questioned how speed and turn limits interacted with boost [P05]. An isolated report about a different mechanic. | Explain changes in mode. Keep boost disabled in the first comparison and revisit only if it changes the outcome. |

### Which version is worth trying?

| Option | Player choice | Learning burden | Main risk |
| --- | --- | --- | --- |
| Always assisted | Simplest way to turn and recover | Low expected burden | A pilot cannot intentionally maintain the original path through this maneuver. |
| Temporary drift with rotation help | Choose when to separate facing from travel | Learn one new action and a travel cue | Two kinds of assistance may feel inconsistent. |
| Full manual comparison | Direct control over sliding and counter-rotation | More correction to learn | Errors can snowball, but experts may value that control. |

These are predictions. Prefer the middle option for a trial. If full manual gives equally reliable recovery after practice and pilots find it more expressive, revisit that choice. If the maneuver adds little, keep the simpler baseline.

## 4. Feature register

| ID | Proposed behavior | Priority | Disposition |
| --- | --- | --- | --- |
| F01 | Recover assisted control | Essential | Proposed |
| F02 | Turn while coasting with rotation help | Experiment | Proposed |
| F03 | Read the direction of travel | Essential for the drift trial | Proposed |
| F04 | Choose hold or toggle | Experiment | Proposed |
| F05 | Offer a sustained fully manual mode | Later | Proposed deferral |
| F06 | Navigate automatically to the target | Excluded | Proposed exclusion |

### F01 · Recover assisted control

- **Outcome and rule** — Start assisted. When drift ends with no steering or thrust command, indicate assistance and progressively oppose residual rotation and lateral slip. Do not teleport, reverse the path instantly or infer a target. Without a predictable return, the player cannot safely attempt a pass.
- **Failure and recovery** — If the game loses input focus, cancel drift. On return show assistance and wait for a fresh drift action. A stale held input must not reactivate it.
- **Basis and boundary** — A02 and G01 document related assists. T02 suggests recovery matters. Focus handling is a precaution. Confidence in preferred recovery speed is low. Motion behavior may be reusable. Recovery rate is game policy and focus handling belongs with input.
- **Check** — End a sideways pass and observe declining slip with no jump. Repeat during loss of focus. Fail on unwanted reactivation. Ask pilots how they knew control had returned.

### F02 · Turn while coasting with rotation help

- **Outcome and rule** — From steady travel with no thrust or outside force, engage drift and turn. Changing facing alone preserves the travel path. Releasing the turn input slows rotation while drift stays active. Mark the mode distinctly.
- **Failure and recovery** — Drift from rest cannot create speed. Ending drift returns to F01. A collision may change motion and must never be silently undone.
- **Basis and boundary** — A02 supports treating the two assists separately. A03, G01 and T01 motivate retained travel. The combined rule is unproven. Motion is a possible reusable capability. Choosing which assistance to retain is game policy. No second consumer has been established.
- **Check** — Turn across a marked course, then release steering. Fail if the path bends solely with the nose or if spin continues unopposed. Ask whether the pilot could track the target without losing the intended exit.

### F03 · Read the direction of travel

- **Outcome and rule** — When aim and travel diverge, distinguish them by shape or position without relying on color alone. Give a directional indication for off-screen travel. Without it a player may aim correctly and collide with an obstacle.
- **Failure and recovery** — At rest suppress the travel direction. Re-establish it only when movement is meaningful. Avoid a wobbling direction while nearly stationary.
- **Basis and boundary** — T02 supplies a problem, A02 a related distinction between movement and facing. Neither proves this display will help. This presentation depends on motion information, with no influence on motion itself.
- **Check** — Fly sideways, reverse and stop. Fail if the indicator reports aim as travel or implies motion at rest. Ask which opening the ship will cross before it reaches the markers.

### F04 · Choose hold or toggle

- **Outcome and rule** — Test holding to drift and releasing to return against pressing once to enter and again to leave. Both report the same state and permit immediate exit. Change the preference while assisted.
- **Failure and recovery** — Losing focus cancels either mode per F01. A held button cannot repeatedly switch modes.
- **Basis and boundary** — T01 suggests pilots differ in how long they stay unassisted. The preferred binding remains unknown. The sustained-input concern is an accessibility hypothesis. Input mapping changes should leave F02 behavior equivalent.
- **Check** — Repeat the same maneuver with each control. Fail on double activation or different travel from equivalent actions. Ask about fatigue and accidental activation, including players who find holds difficult.

**F05 · Later** — P02 is a reason to test manual flight as a comparison. Shipping a separate mode adds a learning and balance burden. Revisit if experienced pilots consistently express a loss of control or the comparison favors it.

**F06 · Excluded** — A04 documents automatic steering. It would take over the decision being tested. Reopen for a separate navigation or accessibility brief.

## 5. Smallest useful comparison

Use the same ship, target, speed, gap, view and practice opportunity. Disable boost. Try a baseline pass with normal assistance, then rotate the order of the two drift variants across pilots. Hold the cue and activation method constant for that comparison. Test cue and input variants separately to avoid confusing their effects.

Record intended versus actual exit, missed passes, overshoots, time to regain control, unplanned mode changes and what direction pilots predict. Include new and experienced pilots on the intended devices. Ask where the ship felt responsive, when it became confusing and whether the slide created a worthwhile tactical choice.

If the assisted slide fails to improve recovery over manual flight or pilots cannot predict the path, reconsider F02 or F03 separately. If the control preference changes fatigue without changing motion, keep the choice. No playtests have occurred.

## 6. Decisions and questions for design

**r1 · Initial research draft.** No producer decision recorded. Whether to keep rotational help, the activation method and the travel cue remain open. Exact rates, thresholds, camera treatment, collision interaction, assist balance and any multiplayer implications belong to full design. No module placement or service has been selected.

## 7. Research record

Sources consulted 2026-12-31. Search concepts included spaceship controllers, coasting, assist, counterthrust, sliding turns, aiming, wobble and travel direction. Unity Asset Store, Fab, vendor guides, a historical game guide, Steam and Reddit were used. Current-build play, review prevalence, controller-specific reach and accessibility outcomes remain unverified. No paid assets or game builds were tested.

- **A01** · [Sci-Fi Ship Controller 2](https://assetstore.unity.com/packages/tools/physics/sci-fi-ship-controller-2-349952) · Unity Asset Store, SCSM. Latest version and release fields showed 2.0.8, 2026-12-28.
- **A02** · [SCSM manual 2.0.7](https://img1.wsimg.com/blobby/go/be22bffd-a12f-47a1-88ac-f8e124ba119b/ssc_manual-d4e6e63.pdf#page=18) · pp. 18–19, Control tab, and [p. 44, camera rotation](https://img1.wsimg.com/blobby/go/be22bffd-a12f-47a1-88ac-f8e124ba119b/ssc_manual-d4e6e63.pdf#page=44). The behavior described belongs to this manual revision.
- **A03** · [Prototype Spaceship](https://www.fab.com/listings/7ed182ed-00e2-4a81-96d6-bef911d36638) · Fab, Triple Cat Nine Studio. Description, continued motion and rating. Package version unknown.
- **A04** · [Prototype Spaceship documentation](https://triplecat9.wordpress.com/asset-prototype-spaceship/) · Triple Cat Nine Studio, 2023-10-26. Default Inputs, Extension and Autopilot sections.
- **A05** · [Arghanion’s Space Ship Flight System](https://www.fab.com/listings/62a69df5-b447-415d-8d91-82f9f1a46894) · Fab, Arghanion’s Puzzlebox. Current Features and tutorial sections S3, S7 and S11. Unreal Engine 5.8 stated. Package version unknown.
- **A06** · [HoverDrive](https://www.fab.com/listings/e20e1f15-f356-496f-bf41-0ca29c4f68ed?lang=en) · Fab, Alpha-XP. Long Description, drive versus flight modes and telemetry. Package version unknown.
- **A07** · [Perseus Class Battlecruiser Spaceship](https://www.fab.com/listings/7876f010-7483-4cef-a30a-4ebcb18e4cfa) · Fab, MSGDI. Description and included formats, scope exclusion. Package version unknown.
- **G01** · [Elite Dangerous Players Guide v2.40](https://d1wv0x2frmpnh.cloudfront.net/elite/website/assets/English-PlayersGuide-Latest.pdf#page=24) · Frontier, Basic Flight, Flight Assist, printed p. 44. Guide change log ends 2017-10-06. Historical PDF consulted through indexed text. The linked edition can change.
- **P01** · [Flight Assist Off Advice](https://steamcommunity.com/app/359320/discussions/0/596287971492261637/) · Steam, 2025-10-06, reply #3. Tactical switching.
- **P02** · [Same Steam discussion](https://steamcommunity.com/app/359320/discussions/0/596287971492261637/) · 2025-10-06, reply #6. Sustained manual play on mouse and keyboard.
- **P03** · [Should a casual player bother learning FA Off?](https://www.reddit.com/r/EliteDangerous/comments/1ti3t6z/should_a_casual_player_bother_learning_fa_off/) · Reddit, opening post. Relaxation, direct control and docking difficulty.
- **P04** · [Flight Assist Off. I just can’t beat the wobble.](https://steamcommunity.com/app/359320/discussions/0/2521401367314572408/) · Steam, 2020-06-19, opening post. Keyboard and mouse corrections in asteroid fields.
- **P05** · [FA off is extremely confusing for this new player](https://www.reddit.com/r/EliteDangerous/comments/1i15l3t/fa_off_is_extremely_confusing_for_this_new_player/) · Reddit, opening post. Enjoyment and unexpected limits.

Fab publication dates and exact Reddit dates were not established from the opened pages. Player build versions are unknown. The player sample is deliberately small and self-selected.

## 8. Review

Would you keep rotational help in F02, change the exit behavior in F04, or test a different way to show travel in F03? Plain-language edits are enough. This example has no approval or handoff authority.
