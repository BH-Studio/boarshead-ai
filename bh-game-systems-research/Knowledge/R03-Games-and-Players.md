# R03 · How games work and what players experience

**BH Game Systems Research 1.0.0** · Use for every named or selected game. Keep behavior evidence and opinion evidence distinct.

## Reconstruct the player experience

Start with first-party help, manuals, tutorials, patch notes, talks and postmortems. Follow with reliable gameplay footage or detailed guides to check visible behavior. For each game, identify title, edition, platform, mode and version or evidence period. State what was actually checked. A manual can document an older design. A later discussion cannot certify the current build.

Create one small profile per game. Answer only the relevant questions, including meaningful differences from the others.

| Question | What to capture |
| --- | --- |
| Why use this system? | The player goal, pressure, reward and neighboring systems |
| What does a player do? | Starting state → input or choice → applied rule → visible result → next decision |
| What limits it? | Costs, timings, capacities, tradeoffs, assists and progression |
| How does the player learn? | Feedback, signposting, onboarding, accessibility and alternate controls |
| What goes wrong? | One failure or ambiguous state, penalty, recovery and any lasting consequence |
| How was it built? | Publicly documented mechanism, exact source, version and applicability. Mark unknown internals explicitly. |
| What travels well? | A principle worth borrowing, an important mismatch and one risk to test |

Use specific evidence for the specific claim. A demonstration can show a ship turning while traveling sideways. It cannot establish a physics solver or network authority. A developer talk about a prototype cannot establish a shipping rule. A patch promising a fix does not establish that frustration disappeared. Cite exact pages, headings, timestamps or posts. For technical internals prefer attributable engineering accounts, published documentation or authorized source material. Describe the behavior honestly when internals are unavailable.

Compare across games by the same player task. Explain why apparently opposite systems can each work for their audience. If a named game has no relevant system, report the mismatch with evidence where possible and use only a defensible analogy. Keep each requested title visible even if evidence is limited.

## Find player experiences

1. Search by game, mechanic, action and consequence. Seek enjoyment, mastery, convenience, frustration, confusion, accessibility barriers, workarounds, reasons to disable a feature and defenses of contested design. Include neutral how-to discussions and positive terms to reduce complaint bias.
2. Prefer firsthand accounts in relevant Steam reviews, platform reviews, game forums, community discussions and public playtest reports. Vary venues where possible. Look for recent evidence and earlier accounts around significant changes. Include less visible perspectives when relevant. Reviewers, creators, developers, asset purchasers and players may provide different kinds of evidence. Label them accurately.
3. For a normal study, try to find independent player accounts in at least two venues per major comparison when available. Expand the sample for controversial decisions. Focus on the system. An overall game rating is insufficient. Open relevant threads and inspect context, including replies that disagree.
4. Identify distinct accounts, threads and source families. Collapse repeated posts, quotes, reposts and several comments by one person about one incident. When several accounts occur in one thread, note the shared context. Record known platform, mode, familiarity and input method only when supported. Do not guess identity across sites.
5. Record counts only for material actually coded. Distinguish selected examples from a systematic sample. State the date range, selection method, language, sample unit and bias. Avoid percentages for anecdotal material. Votes and likes measure visibility. Never present them as independent player reports or extrapolate to all players.

## Turn observations into decisions

Use stable IDs for game sources (G01), player sources (P01) and themes (T01). One thread may support opposing claims. Cite each post with its own locator and use the same underlying URL when necessary. Paraphrase. Avoid private information, long quotes and invented comments.

For each theme write a short row.

| Theme | Signal and context | Counterevidence or limit | Implication |
| --- | --- | --- | --- |
| T-ID | What was valued or disliked, by whom, when and why, with P-IDs | Another experience, possible confound or missing group | Design tension, affected F-IDs and a test |

Distinguish the reported symptom from the proposed cause. “I cannot see where I am going” might be a missing cue, insufficient onboarding, a control setting or visual overload. Preserve conflicting preferences rather than averaging them. Check whether an apparent dislike is an intentional challenge with a valued payoff. Describe severity and consequences separately from recurrence.

- **Isolated** means one independent account, even if frequently quoted.
- **Repeated in this sample** needs independent accounts in separate discussions or contexts. Report actual support.
- **Mixed** means credible disagreement or context-dependent preferences. Identify the split.
- **Unknown** means evidence does not establish the point. A search returning no complaints cannot establish satisfaction.

Calibrate confidence for each claim. A directly documented rule may have strong support while its appeal remains uncertain. A current corroborated finding merits more confidence than an old, single or indirect account. State what would reduce uncertainty. Use a design hypothesis when an experience is plausible but unsourced.

## Keep a portable source index

For every A, G and P source record a stable ID, human-readable linked title, publisher or venue, author or post locator where useful, publication or update date if known, relevant build or scope, precise section and a short statement of what it supports. Record a shared access date once when possible. Preserve missing dates as unknown. If only a cached copy was visible, say so. Link directly to the original source. Omit search pages and temporary session references. For supplied material with no public URL, use a document name and section or a message label and a short paraphrase. Label hypothetical, private and unverified inputs. Never invent a link or expose a private location.

If a source cannot be opened, seek another legitimate source. Mark the remaining gap and avoid unsupported attribution. When the producer excludes game research, respect that boundary. When the producer excludes all player evidence, say how that limits the recommendation. Continue with the available work.
