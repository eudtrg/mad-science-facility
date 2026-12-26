# One Building Built by Many Hands

## What the video shows
- While one SCV on the left builds a Command Center, the one on the right gets 2 SCVs, 2 Probes and 2 Drones working together and finishes six times faster. SCVs show welding sparks, Probes their beam and Drones their work motion, all stock.
- Ten workers from two allied players build one Command Center together, ten times faster. Four Battlecruisers 528 pixels away behind a wall finish a Starport while hovering in place.
- A Nexus and a Comsat Station are rushed by many builders, then the helpers drop off just before the end, and the warp flash and add-on completion play normally. When a Supply Depot under construction is destroyed, every worker on it stops and returns to idle.

## Concepts
```
 Is Building (SCV), order 33 ── every frame: check the target's completed bit → branch on state
        │
        ├─ state 0 → 2 : walk to the building → state 2 asks "is someone else building it?" and cancels if so
        │
 ① States 7 and 4 ── skip state 2 into the build loop → no owner check → many, allied, all-race builders
 ② State 1        ── an unused slot → jump to build progress with no movement or work animation → remote build
        │
        ▼ Terran main buildings just complete; for the rest
 ③ Early release  ── when time left ≤ (helpers + 1), clear each helper's target field
```

### ① States 7 and 4 — skip the one-builder lock
→ Concept card: [Current order](concepts/current-order.md)

[Is Building (SCV)](reference.md#dat-orders-33) checks the target building's completed bit every frame, then branches on [Main Order State](reference.md#cunit-4e). A normal SCV walks to the building in state 0 and moves to state 2. The check that looks at the building's builder field ([Connected Unit](reference.md#cunit-80)) and cancels the order if another worker is already there exists only in state 2.
- Writing state `7` or `4` directly skips that check and enters the build loop. The loop does not check ownership either, so allied workers, Probes and Drones each cut the building's remaining build time by 1 and raise its hit points every frame. The number of builders is the speed multiplier.
- State 7 plays the worker animation (animation 15), so SCVs, Probes and Drones all show their stock welding and work effects.
- The unfinished building must have been started with a stock build order ([Build (SCV)](reference.md#dat-orders-30), [Build (Probe)](reference.md#dat-orders-31), [Place Add-On](reference.md#dat-orders-36)). Do not use it on completed buildings created by triggers.

Each builder needs just three fields written, once.

```eps
// Attach builder u to unfinished building bldg (workers 7/4, non-workers 1)
function assignCoopBuilder(u, bldg, state) {
    if (isCompleted(bldg) == 1) return 0;
    const isWorker = isWorkerWithAnim15(u);    // SCV, Drone, Probe only
    if (state != 1 && isWorker == 0) return 0;
    dwwrite(u + 0x5C, bldg);   // Order Target Unit: building to share
    bwrite(u + 0x4E, state);   // Main Order State
    bwrite(u + 0x4D, 33);      // Main Order ID: Is Building (SCV)
    return 1;
}
```

### ② State 1 — non-workers build remotely in place
State 1 in the branch table is an unused slot. It calls neither movement nor the work animation and goes straight to the build progress code.
- A Battlecruiser hovering on the far side of the map advances construction without moving a single pixel.
- On completion it only calls animation 12, which ends the work, and returns to idle. Most non-workers such as Battlecruisers and Marines have that animation declared, but Siege Mode Tanks (`25`, `30`) and Eggs, Cocoons and Lurker Eggs (`36`, `59`, `97`) do not.

### ③ Early release — keep completion from running twice
Terran main buildings ([Building Is Constructed (Terran)](reference.md#dat-orders-44), not add-ons) run to completion on their own once builders are attached. Even with several builders in the same frame, the first to finish sets the completed bit and the rest exit at the order's entry, so it never completes twice.

Terran add-ons, Protoss warp buildings ([Building Is Constructed (Protoss)](reference.md#dat-orders-48)) and Zerg morphing buildings ([Zerg Build Self](reference.md#dat-orders-45)) are different. Each frame, watch the building's [Remaining Build Time](reference.md#cunit-ac), and once it reaches `(helpers + 1)` or less, write `0` to each helper's [Order Target Unit](reference.md#cunit-5c).
- Order 33 notices the empty target in the same frame, turns off the work animation and returns to idle. The add-on's parent field ([Connected Unit](reference.md#cunit-80)) is untouched, so the add-on stays attached.
- Tell add-ons apart by [Unit Type](reference.md#cunit-64), or by the parent's [Secondary Order ID](reference.md#cunit-a6) being [Build Add-On](reference.md#dat-orders-37). Completion is bit 0 of [Status Flags](reference.md#cunit-dc).

```eps
// Release a helper just before completion
var th = helperCount + 1;
if (th < 2) th = 2;
if (isCompleted(bldg) == 1 || wread(bldg + 0xAC) <= th) {
    dwwrite(builder + 0x5C, 0);   // clearing Order Target Unit sends it back to idle
}
```

## Caveats
- **Always release early on add-ons, Protoss and Zerg buildings.** For add-ons, the parent's [Build Add-On](reference.md#dat-orders-37) calls completion again without re-checking, so the completed count goes up by 2. Protoss buildings lose the warp flash and shield finish; Zerg buildings lose the morph and creep spread.
- **Use states 7 and 4 only for SCVs (`7`), Drones (`41`) and Probes (`64`).** Only these three declare stock animation 15. Putting a Battlecruiser or Marine in state 7 or 4 reads an undeclared animation and freezes the sprite. Non-workers must use state 1 only; do not assign units without animation 12 (doing so spawns a rock or corrupts the graphic at completion).
- **Do not let non-workers build their own gas buildings.** That means Refinery (`110`), Extractor (`149`) and Assimilator (`157`). The completion step has no worker check, so a unit that finishes its own player's gas building switches to [Move to Harvest](reference.md#dat-orders-79). A worker simply starts harvesting as in stock, but units like Carriers and Reavers get their internal fields corrupted.
- **If the building is destroyed mid-construction, the engine clears the order target.** On the next frame every helper stops and returns to [Guard (Normal)](reference.md#dat-orders-2), so no manual cleanup is needed.
- **No global data is written.** Only three fields on each builder change, so stock construction and other players are unaffected.
