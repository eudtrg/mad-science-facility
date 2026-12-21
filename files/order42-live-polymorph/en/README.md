# On-the-Spot Unit Transformation

## What the video shows
On the left is an allied hero Marine with 5 kills and a Defensive Matrix; on the right are two enemy Battlecruisers (the left one is the target, the right one is a stock comparison).

- `[J]`: The Marine becomes an Ultralisk through the stock Zerg hatching effect, and pressing again turns it back into a Marine.
- `[K]`: The Marine switches between an air Battlecruiser and a ground Archon in a single tick. Selection, kill count and Defensive Matrix stay, and the selection circle and command card change to match the new unit.
- `[L]`: The attacking enemy Battlecruiser turns into a weaponless Kakaru, then a Bengalaas, then back into a Battlecruiser.

## Concepts
```
 Stock Unit Morph (order 42)  state 0: check source type and supply, turn into an egg
                              state 1: wait for the hatch timer
                              state 2 + signal bit 4: replace with the target unit in the build queue
        │
 ① Enter state 2 directly ── skip the first two steps and start at replacement
        ▼ next frame
 ② Swap the insides       ── same unit address; only sprite, collision box and movement are new
        ▼
 ③ How it finishes        ── no construction image: done that frame; Zerg: stock hatching effect
```

### ① Enter state 2 directly — skip the larva and egg steps
→ Concept card: [Current order](concepts/current-order.md) · [Build queue](concepts/build-queue.md)

[Unit Morph](reference.md#dat-orders-42) is the order a larva uses to become a unit through an egg. Minerals and gas are already taken when the unit is queued normally; state 0 checks the source type and supply, then turns it into an egg or similar. State 1 waits for the hatch timer, and state 2 with signal bit 4 set performs the actual replacement with the target in [Build Queue 1](reference.md#cunit-98).
- Write the target to [Build Queue 1](reference.md#cunit-98), `0` to [Build Queue Slot](reference.md#cunit-a4), then give the order with [Main Order State](reference.md#cunit-4e) `2` and [Order Signal](reference.md#cunit-4f) `|= 4`. The larva check and egg step are both skipped.
- This is a fast order that runs ahead of the 9-frame [Order Queue Timer](reference.md#cunit-85), so the replacement happens on the very next frame.

```eps
function castPolymorph(u, targetUid) {
    wwrite(u + 0x98, targetUid);             // Build Queue 1: target unit type
    bwrite(u + 0xA4, 0);                     // Build Queue Slot
    bwrite(u + 0x4E, 2);                     // state 2: skip checks and egg step
    bwrite(u + 0x4F, bread(u + 0x4F) | 4);   // signal bit 4: replace now
    bwrite(u + 0x4D, 42);                    // Main Order ID: Unit Morph
}
```

### ② Swap the insides — the address stays, so everything carries over
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

The replacement step releases the old sprite and images and removes the old unit from the collision boxes and the air unit repulsion grid. It then fills the same unit slot with the target's new sprite, collision box, movement speed and ground/air nature. Unlike briefly changing [Unit Type](reference.md#cunit-64), the engine rebuilds everything for the new type.
- The unit address does not change, so the selection and hotkey groups (1–0) are kept. [Kill Count](reference.md#cunit-8f) is not touched either.
- The UI update then switches the selection circle, wireframe and command card to the new unit, and reattaches the overlays of 8 status buffs such as Defensive Matrix and Irradiate at the new size (small, medium, large).

### ③ How it finishes — instant completion or Zerg hatching
- Targets with [Units.dat - Construction Animation](reference.md#eud-6610b0) `0`, such as Terran, Protoss and critters, fill hit points and shields to the target's maximum and finish that frame.
- The 20 Zerg types with a construction image, such as Ultralisk (`39`), Zergling (`37`), Hydralisk (`38`) and Mutalisk (`43`), move on to [Zerg Birth](reference.md#dat-orders-41) and finish after about 15 frames of the stock hatching effect.
- Targets that hatch in pairs, such as Zergling (`37`), Scourge (`47`) and Devouring One (`54`), spawn one more unit at the end of hatching and split into two.
- When hatching into an air Zerg unit, the Y position drops by 42 pixels. Pair hatches like the Scourge and cases where the previous type was a Cocoon skip this correction.

### Why no rock appears
Non-Zerg targets do not request a morph animation at all. The hatching animation (13) that Zerg targets call is declared in all 12 Zerg construction images. The reattached buff overlays and selection circle do not use that animation either, so the rock that appears when a missing animation is called never shows up.

## Caveats
- **Exclude turreted units as both source and target.** Turning a turreted source ([Sub Unit](reference.md#cunit-70) not 0: Tanks, Goliaths) into an ordinary unit makes the engine reference the empty subunit number `228` and crash. Turning an ordinary unit into a target that needs a turret gives an incomplete unit with no turret or weapon. Check that [Units.dat - Subunit 1](reference.md#eud-6607c0) is `228` on both sides.
- **Only use non-building unit types `0..105` as targets.** The ready-sound table read right after the transformation only goes up to 105, so 106 or higher reads past it. Filter buildings and subunits out of both source and target with `0x01` and `0x10` in [Units.dat - Advanced Flags](reference.md#eud-664080).
- **Filter burrowed, loaded, disabled and hangar units.** Burrow is not lifted by the transformation. Carriers and Reavers (including Gantrithor and Warbringer) get their hangar link cleared to 0, orphaning Interceptors or Scarabs. Use [Status Flags](reference.md#cunit-dc) for incomplete, burrowed and loaded units and [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) and [Maelstrom Timer](reference.md#cunit-124) for disabled ones, and skip dying or upgrading units too. A transport carrying passengers cannot have its internal passenger list read, so use this only on empty transports or ordinary units.
- **Stats and counts are reset.** After the transformation, hit points and shields are at the target's maximum and energy at 25% of maximum (usually 50). Changing to a target that is not invincible in stock clears the invincible flag. The no-interrupt-while-attacking flag is cleared automatically, so firing units can be transformed safely. Total unit count and supply used stay correct, but because state 0 is skipped, each transformation adds an extra 1 to the completed unit count and an extra one-unit share of the target's [Units.dat - Supply Provided](reference.md#eud-6646c8) to supply provided.
- **Watch the terrain and critters.** Turning an air unit over water or empty space into a ground unit does not crash, but it gets stuck on unwalkable tiles. The 6 critters (`89, 90, 93, 94, 95, 96`) keep a single selection, but are dropped from the group automatically when several units are selected together.
