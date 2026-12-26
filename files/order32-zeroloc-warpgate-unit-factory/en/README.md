# Protoss Units Warping In Beside a Shuttle

## What the video shows
- `[J]`: Two Zealots and a Dragoon warp in right beside a Shuttle through a blue hologram and a white flash, then fight and win.
- `[K]`: Raszagal, a Corsair and a Carrier warp in one after another. The Corsair looks like a Scout only during the flash and returns to its own sprite when done.
- `[L]`: Selecting a warping Dragoon alone and cancelling with `ESC` refunds the full 125 minerals and 50 gas. Getting destroyed by attacks mid-warp causes no trouble, and units also warp in beside a moving Shuttle.

## Concepts
```
 T   ① Build order on the caster ── order 32 on a Shuttle takes resources and supply and creates a unit
          │                          the new unit goes into the hidden list and its address stays on the caster
          ▼
 T+1 ② Reset the caster          ── put the Shuttle back on its default order right away
     ③ Move to the visible list  ── order 29 state 3 on the new unit moves it to the visible list
          │
          ▼
 T+2 ④ Warp effect and finish    ── order 48 state 1: 20-frame hologram → 48-frame flash → complete
```

### ① Build order on the caster — the Shuttle builds a unit like a Probe
→ Concept card: [Current order](concepts/current-order.md) · [Build queue](concepts/build-queue.md)

Giving the caster [Create Building (Probe)](reference.md#dat-orders-32) immediately runs state 2 of [Build (Probe)](reference.md#dat-orders-31). That step checks and deducts the player's [Player Minerals](reference.md#game-00), [Player Gas](reference.md#game-30) and Protoss supply ([Protoss Psi Available](reference.md#game-3174), [Protoss Psi Used](reference.md#game-31a4), [Protoss Psi Max](reference.md#game-31d4)), creates a unit of the type in [Build Queue 1](reference.md#cunit-98), and leaves its address in the caster's [Order Target Unit](reference.md#cunit-5c).
- Write the type to [Build Queue 1](reference.md#cunit-98), the position to [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), and set [Build Queue Slot](reference.md#cunit-a4) to `0`.
- A moving caster stays in state 2 and waits until it stops before building. To make it build in the same frame, set [Target Pos X](reference.md#cunit-10), [Next Movement Waypoint X](reference.md#cunit-18) and [Next Target Waypoint X](reference.md#cunit-1c) to the current position and mask [Movement Flags](reference.md#cunit-20) with `0xF9` to clear the moving bits.
- Setting [Order Queue Timer](reference.md#cunit-85) to `0` avoids a delay before the next order. Clear [Order Target Unit](reference.md#cunit-5c) to `0` beforehand; if it is still 0 the next frame, creation failed.
- The 6 types with a placement box under 32 pixels (Probe `64`, Zealot `65`, High Templar `67`, Fenix Zealot `77`, Tassadar `79`, Aldaris `87`) run the tile check loop zero times, so they pass even where ground units stand. The other 15 need a buildable, explored 1×1 tile with no ground unit on it (2×2 for Carrier `72` and Gantrithor `82`).

```eps
// Tick T: give the caster the build order
wwrite(caster + 0x98, uid);   // Build Queue 1: unit type to summon
bwrite(caster + 0xA4, 0);     // Build Queue Slot
wwrite(caster + 0x58, tx);    // Order Target X
wwrite(caster + 0x5A, ty);    // Order Target Y
dwwrite(caster + 0x5C, 0);    // Order Target Unit: cleared to detect failure
bwrite(caster + 0x85, 0);     // Order Queue Timer
bwrite(caster + 0x4D, 32);    // Main Order ID: Create Building (Probe)
```

### ② Reset the caster — put it back on the next frame
At `T+1`, read the new unit's address from the caster's [Order Target Unit](reference.md#cunit-5c). No list search is needed. Then clear that field and set the caster's [Main Order ID](reference.md#cunit-4d) back to its type's [Units.dat - Human Init Action](reference.md#eud-662268) (Guard `2` if that is 0).
- Left alone, the caster requests animation 12 at state 3 of [Build (Probe)](reference.md#dat-orders-31). A caster without that animation can end up as a rock.

### ③ Move to the visible list — pull the hidden unit out
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

The unit the build order creates is not a building, so it is linked into the hidden unit list. While it sits there, the warp-in order does not run.
- At `T+1`, give the new unit [Infest (Queen)](reference.md#dat-orders-29) state `3` and write `0` to [Remaining Build Time](reference.md#cunit-ac). Hidden unit processing moves it to the visible list without following the target address, and switches it to its default idle order.
- On enclosed terrain this promotion fails and order 29 stays. Before the next step, always check that [Main Order ID](reference.md#cunit-4d) is no longer 29.

### ④ Warp effect and finish — the engine wraps it up
Once promotion is confirmed, at `T+2` give [Building Is Constructed (Protoss)](reference.md#dat-orders-48) state `1`, OR bit `1` into [Order Signal](reference.md#cunit-4f), and write `1` to [Remaining Build Time](reference.md#cunit-ac). The engine plays a 20-frame blue hologram followed by the 48-frame white flash of the stock warp animation, then completes the unit.
- States 1 and 2 skip the step that counts build time down, so the `1` survives until completion. The completion routine then fills hit points and shields to 100%.
- A warping unit has the cancel button set. Selecting it alone and cancelling with `ESC` goes through the non-building refund path, returns all resources and removes it cleanly. Being destroyed by attacks mid-warp also follows the stock rules.

```eps
// T+2: start the warp effect on the promoted unit (v)
if (bread(v + 0x4D) != 29) {            // order 29 still there means promotion failed
    bwrite(v + 0x4D, 48);               // Building Is Constructed (Protoss)
    bwrite(v + 0x4E, 1);                // state 1: hologram phase
    bwrite(v + 0x4F, bread(v + 0x4F) | 1); // Order Signal: start now
    wwrite(v + 0xAC, 1);                // full HP and shields on completion
}
```

## Caveats
- **Minerals, gas and Protoss supply must be available first.** The build step checks and deducts the caster owner's resources and supply. The 11 types that cost supply only spawn if a Pylon or Nexus provides it. No global data changes, so other players and units are unaffected.
- **Only 21 types work.** Only `60, 64, 65, 66, 67, 69, 70, 71, 72, 77, 78, 79, 80, 81, 82, 83, 84, 86, 87, 88, 98` are allowed. `61, 63, 68, 73, 75, 76, 85` and the Assimilator `157` are rejected up front.
- **Always reset the caster on the next frame.** Otherwise it requests animation 12 and a caster without that animation can end up as a rock.
- **Keep the target within 68 pixels of the caster.** The engine limit is 70 pixels, but the function uses 68 to leave a 2-pixel margin. Beyond that, it rejects when `clampMode` is 0 and otherwise pulls the position back inside the radius.
- **Prefer an air caster (Shuttle `69`) or a building (Pylon `156`).** Ground casters easily run into the ground region check and ground occupancy collisions.
