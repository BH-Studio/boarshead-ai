# Prompts for BH Game Systems Research

Copy one prompt at a time. Start a fresh research chat for a new system. The producer does not have to complete a questionnaire.

## Start a study

**Minimal**

> Research an inventory system.

**Spaceship flight for Ecliptic Reach**

> Research a complete spaceship flight system for Ecliptic Reach: Letters of Marque. I want the momentum and skill expression that made movement rewarding in the original Tribes, adapted to team spaceship combat. Examine Elite Dangerous, Star Wars: Squadrons and the movement analogy in Starsiege: Tribes separately. Compare assistance, six-axis controls, acceleration, turning, braking, boost, orientation, accessibility, collision recovery and how movement affects team play. Separate candidate portable behavior from game rules and Three.js presentation. Treat these directions as research goals. Return a draft feature specification for my review.

**Inventory with competing design goals**

> Research an inventory system for a co-op salvage game. Compare Diablo II: Resurrected and Valheim. I want loot choices to matter, but my crew should spend little time sorting. Cover capacity, stacking, quick transfer, controller navigation, shared storage, interrupted actions and item loss. Show which ideas conflict. Recommend what to test and what to leave out.

**Reusable framework question**

> Study target selection for a team space shooter and a single-player vehicle game. Identify the behavior each needs. Show what really overlaps, what should remain game-specific and where input or camera assumptions would make reuse fragile. Both are possible use cases. Do not treat them as approved consumers.

**Narrow question**

> Investigate only the tradeoff between automatic pickup and manual confirmation for rare loot. Examine the strongest matching tools and player experiences. Keep the comparison focused on missed loot, unwanted items and interruptions.

## Challenge or extend the evidence

> Which proposed feature is supported mostly by vendor claims? Check whether players actually value it. Find the strongest contrary evidence and change the recommendation only if warranted.

> Recheck the current game version for the complaints behind F03. Separate old behavior, patch claims and reports after the change. Say exactly what you could verify.

> Revisit the highest-risk features for controller users and new players. Keep the accepted scope intact. Explain where the evidence is thin and propose a focused comparison.

> Show me the strongest reason to drop each Essential feature. Identify the smallest coherent set that still delivers the intended experience.

## Review and iterate

> Keep F01. Move F02 to Later. Split F03 into player feedback and an optional assist. Replace anything dependent on F02 and show the impact on checks. Return a complete revised draft. I have not approved the whole specification.

> Summarize the pending choices for review on my phone. Give me your recommendation and one reason to disagree with each. Keep the full specification available.

> Continue from the attached draft. Confirm the system, revision, source coverage and decisions already made. Reopen only the questions affected by my new constraint of gamepad-only controls.

## Approve and take the next step

Use this only for a revision you have reviewed.

> I approve [study ID] [revision] as feature input for full design. Preserve the complete research record. Generate and check a separate DesignInput file for the Designer. Display the intake prompt in chat only.

Attach only the DesignInput file in the game’s BH Codex Harness ChatGPT Project and send the short message displayed in the research chat. If the message is unavailable, use “Start a system from approved research” in the [Designer starters](../bh-agentic-os/bh-codex-harness/chatgpt-project/STARTERS.md). Mention any subsequent game decisions that may affect scope.

## Convert an earlier combined handoff

> I previously approved [study ID] [revision] for design input. Use the attached combined report and its decision record to re-export that scope under v1.1.0. Preserve the original and revision. Compare the new DesignInput against the approved register and decisions. Show the intake prompt separately in chat.

## Investigate a decision after export

> In the research archive for [study ID] [revision], trace the basis and limits of F03. Explain what the producer decided and what was proposed. Keep the approved files unchanged.
