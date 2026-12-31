# Screen and component brief

Put the completed brief in an existing K13 Design page, for example `Interface`. Put the data and host contract in Architecture, for example `InterfaceAdapter`. The producer approves behavior in ChatGPT. Use one row per meaningful state. Omit irrelevant fields and explain any material exclusions. The examples below illustrate a fictional training range.

## Screen flow and interaction

| State | Decision and visible response | Entry and exit | What continues |
| --- | --- | --- | --- |
| Flight | Survive. Show Hull 100% and matching gauge clear of the reticle. | Menu action opens settings. Release owned inputs. | Simulation and snapshot receipt |
| Settings | Change volume. Dialog names each control and shows current value. | Start on Resume. Tab wraps in the dialog. Back returns to flight focus. | Receive damage. Suppress flight commands. |
| Recovered | Read the latest hull immediately, once. | Reacquire capture only with permitted input. | Do not reapply damage. |

Add a row for each applicable transition such as loading, reconnect, timeout, unavailable command and error recovery. Specify what wins if several screens request focus. State who pauses what. Name the default, cancel path, failed save state and reset behavior.

## Component and theme

| Field | Worked example |
| --- | --- |
| Component, parent, variants | Hull indicator in the ship HUD. Normal, critical, unavailable. |
| Model and authority | Committed current and maximum hull, sequence number and ship identity. Ignore superseded snapshots. |
| Format and exact examples | 90/100 shows “Hull 90%”. Use the approved rounding rule. Zero maximum shows “Unavailable”. |
| Screen and accessible output | Named status and proportional fill. Critical state adds a shaped warning and a word. Avoid announcing every animation frame. |
| Theme | Specify font, type sizes, spacing, stroke, foreground, backing surface, focus and severity tokens. Record contrast targets against actual backgrounds. Define reduced motion and high-contrast alternatives. |
| Input | Name actions, who receives them, hardware bindings, repeat, focus neighbors, disabled behavior and fallbacks. Mark passive indicators non-interactive. |
| Lifecycle | Seed on attachment, issue one cue per new hit, release subscriptions on disposal. |
| Performance | State the expected update rate, maximum visible instances, time budget and how it will be measured on the target. |

## Matrix to approve

List viewport, aspect, safe area, UI scale, device, locale, motion mode, scene brightness and expected layout. Include the smallest supported display and a wide display. Try long translated labels and maximum values. Identify regions that must stay clear and specify wrapping, rearrangement or collapse priority. Name the actions that must remain reachable without a pointer.

For each criterion identify the owner, changing field, named runner measurement, independent expectation, deliberately wrong case, restored control and any player observation. Keep production theme assets and title-specific decisions in the game. Promote a shared component only after a second consumer and the existing placement review.
