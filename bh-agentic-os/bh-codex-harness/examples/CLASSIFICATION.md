# Reuse exercise using the Unified Procedural Gameplay Framework

A design asks for crafting at an exclusive station, cooperative construction and themed visuals. Start with the action lifecycle, processing model and actor participation. Challenge every generic assumption against both use cases before proposing an owner.

| Request | Likely placement | Deciding test |
| --- | --- | --- |
| Stable identity, explicit simulation tick and neutral transition helpers | Framework if independently useful | Used without crafting nouns, engine time or a specific game |
| Action start, prerequisites, cancellation, progress and completion | Optional gameplay module | Simulate crafting and construction from distinct configurations |
| Transformation of validated inputs into outputs | Optional processing module | A different approved recipe set changes data only |
| Exclusive occupancy versus cooperative contributions | Configurable participation policy when semantics are shared | A second worker is rejected for the exclusive station and accepted for a cooperative build |
| Item list, recipe amounts, station unlocks, inventory restrictions and prices | Game rules and content | Changing the title changes these values or choices |
| Authoritative completion and idempotent grants | Server invokes reusable logic | Duplicate completion grants exactly once even after retry |
| Durable save or matchmaking provider | Online service behind an approved port | Replace provider with a fixture without changing simulation |
| Mesh, animation, audio cue, controls and engine events | Host adapter | A theme swap leaves authoritative outcomes unchanged |

## Test the proposed extraction

1. Capture baseline outcomes, including invalid requests and interruption. Establish comparable input state, seed and clock.
2. Apply two materially different consumers. A recolor or renamed item does not create a second consumer. Verify cancellation, resumption, capacity and duplicate completion separately.
3. Attempt to remove title policy, presentation and third-party SDKs from the proposed reusable module. If it still needs these, split the responsibilities or keep the affected portion with the title.
4. Record the dependency delta, version impact and actual consumer regression check. Request a design revision before promoting shared behavior. Do not convert game-specific inventory or economy choices into universal defaults.

This is a classification exercise. It supplies no gameplay implementation and makes no claim about the readiness of a commercial project.
