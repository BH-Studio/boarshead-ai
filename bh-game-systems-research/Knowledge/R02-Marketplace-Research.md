# R02 · Identify leading marketplace assets and extract their features

**BH Game Systems Research 1.0.0** · The research question is what the strongest relevant tools let a designer or player do.

## Find the field

1. Search the [Unity Asset Store](https://assetstore.unity.com/) and [Fab](https://www.fab.com/), including older Unreal Marketplace names where useful. Add a specialist market such as the Godot Asset Library or itch.io when it has relevant tools. Respect a specified market or engine. Include free and paid options when relevant. A documented open-source system may be a useful comparator outside the marketplace ranking.
2. Run more than one search family. Combine the system name, a player verb, technical synonyms, and one narrow problem. Try “spaceship controller”, “six axis inertial movement” and “rotation dampening flight assist”. For inventory, try “item container”, “partial stack transfer”, “grid backpack controller navigation” and “shared stash”. Search official docs, release notes, tutorials and limitations for promising candidates.
3. Look for current popular listings, established alternatives, unusual specialists and counterexamples. Screen implementations for the actual job. Exclude visual packs, icons, isolated meshes and unrelated templates unless that is the requested job. Follow a rebrand or upgrade to the current family. Merge bundles, forks with identical behavior, reposts and the same product sold on two stores. Name meaningful differences across editions. Record why notable near matches were excluded.
4. For a typical broad system, aim to inspect about 8–12 plausible products and profile the strongest 4–6 when available. For a narrow mechanic, 2–4 direct profiles may be enough. These are research targets, never quotas. Use fewer when evidence is thin. Explain the actual coverage. Do not drop a producer-named candidate without accounting for it.

## Explain “top”

Default to **best match for learning this system**. State this before the ranking. Apply these criteria in order to all candidates. A strong signal lower down cannot compensate for a mismatch higher up.

| Criterion | Evidence of a strong match | Weak or unknown evidence |
| --- | --- | --- |
| Fit to core player actions | Directly covers the critical decision and its consequence | A supporting tool, partial interaction or ambiguous label |
| Quality of feature evidence | Specific rules, examples, limits or verifiable demonstration | Broad promotional language |
| Coverage and distinction | Several relevant parts or a valuable alternative to the leaders | Duplicate approach with little new information |
| Currency and adoption | Dated maintenance, supported versions, visible relevant review volume or documented ranking | No date, few reviews, unclear support or missing market data |

Use ordinal ranks with a brief reason and a limitation per product. Allow ties or present a separate specialist when appropriate. Explain close calls. Keep adjacent references outside the main ranking. If a producer requests top sellers or top rated, seek actual store ordering, filters, region, date, category, rating and review count where available. Report when that rank is unavailable and offer a clearly labeled fit comparison. Search order, ad placement, favorites, star averages and sales are different measures. Never mix storefront metrics into a fabricated score.

## Inspect each finalist

Open the exact listing and check vendor material beyond the listing when available. Record the product, publisher, marketplace, relevant target, version, date, and visible popularity signal if meaningful. Describe the feature set across the scope map. Check default versus optional behavior, limitations, dependencies, display/control requirements and how a designer changes the behavior. Separate player-facing capability from authoring convenience. Record when a manual, demo or review covers a different version from the listing. Preserve evidence of conflicting claims.

Use short stable source IDs such as A01 for the listing and A02 for the manual. Two sources from a vendor still describe one product. Do not claim runtime results from reading a manual. If a store or demo is inaccessible, cite an available source for the limited claim or mark the gap. Do not bypass access controls or require a purchase.

## Normalize for comparison

Use the same name for the same action across products. Distinguish unlike actions sold under one word. “Multiplayer” might mean a demo with shared movement or protection against duplicate item claims. “Drift” may mean reduced tire grip, retained velocity in space or automatic camera motion.

Build a compact matrix. Put capabilities in rows and products in columns, or transpose it for small screens. Include source IDs in headings or cells and explain material variants. Split wide tables by feature family. Label each claim.

| Mark | Meaning |
| --- | --- |
| D | Specific behavior in documentation, including vendor documentation |
| V | Advertised by the seller, behavior unconfirmed |
| O | Observed in a named demo or test, with the exact context |
| S | Supplied description or hypothetical example only. Record the exact input and keep synthetic examples out of real market rankings. |
| N | Explicitly unavailable for this version or mode, with evidence |
| ? | Unverified, unclear or unmentioned |
| N/A | Outside the purpose of the comparison, with reason |

For an ambiguous or partial match, name the part actually covered. A question mark is never a negative. Count a capability only under a clear definition and with a stated denominator of comparable product families. If useful, report “two documented, one advertised, two unknown among five.” Use common, differentiating and missing capabilities to generate questions. A frequent feature has no automatic place in the specification.

## Extract the design lesson

For each leading approach, identify the choice it gives a player, the cost or friction it creates, and the smallest original behavior worth testing. Explain when an attractive feature belongs in the editor, a game rule, an adapter or outside scope. Do not transfer proprietary code, authored assets, distinctive interfaces or branding. Keep buyer feedback about support, setup or documentation in a separate note. Use R03 for players.
