# A Walking Brood Mother That Spawns Larvae

## What the video shows
For pacing, the video shortens creep spread, the wait before the second and later larvae, and egg hatch time.

- `[J]`: On creep on both banks of a river with no Hatchery, a Mutalisk and an Ultralisk spawn larvae. When the Mutalisk moves fast across the river by more than 256 pixels, its larvae grow to four or more and cross the water to keep following it.
- `[K]`: A Terran player with no Zerg supply has a Battlecruiser, an Archon and an Academy spawn larvae. A Zergling morph is cancelled at first, but after morphing an Overlord to open Zerg supply, Zerglings come out too.
- `[L]`: Larvae under a mother stopped off creep stay alive. When an off-creep mother and an on-creep mother are shot down at the same time, the off-creep larvae die at once and the on-creep larvae survive without a mother.

## Concepts
```
 ① One byte, secondary order 78 ── Secondary Order ID ← 78. Checks neither unit type nor building
        │ every 9 frames
        ▼
    fewer than 3 linked larvae in the 256px box around the mother? ── count the timer down, spawn a larva at the creep edge at 0
        │ if the mother runs more than 256px away, old larvae fall outside the box → four or more
        │
 ② Zero-tick Hatchery swap ── type-specific shared fields are writable only as a Hatchery, so swap briefly and zero them
 ③ Following larvae        ── collision-free straight movement crosses water; they live off creep while the mother lives
 ④ Non-Zerg players        ── morph a supply-free Overlord first to open Zerg supply
```

### ① Secondary order 78 — larva spawning that ignores unit type
→ Concept card: [Current order](concepts/current-order.md)

When [Secondary Order ID](reference.md#cunit-a6) is [Is Spawning Larva](reference.md#dat-orders-78), the handler checks neither unit type nor the building bit. It runs every 9 frames when [Order Queue Timer](reference.md#cunit-85) hits 0, and only skips neutral P12.
- If fewer than 3 larvae whose [Connected Unit](reference.md#cunit-80) is the mother are inside a 256-pixel box in every direction from the mother, it counts [Building - Larva Spawn Timer](reference.md#cunit-ca) down and, at 0, creates a larva owned by the mother's [Player ID](reference.md#cunit-4c) at the creep edge.
- Larvae chase the mother at 2 pixels per frame (about 48 pixels per second). A faster mother that moves more than 256 pixels leaves its old larvae outside the box, so one mother goes past the Hatchery's 3-larva limit to four or more.
- Written once, the engine keeps spawning with no ongoing trigger. To stop, write `23`, [Nothing 2 (Normal)](reference.md#dat-orders-23), to [Secondary Order ID](reference.md#cunit-a6).

### ② Zero-tick Hatchery swap — clear the shared fields safely
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

The spawn timer [Building - Larva Spawn Timer](reference.md#cunit-ca) and the four-direction spawn weights (at [Resource - Resource Count](reference.md#cunit-d0) and [Silo - Ready](reference.md#cunit-d4)) are shared fields whose meaning depends on unit type. Writing them directly on an ordinary unit hits the type check and the write is silently ignored.
- Right before attaching, within the same tick, change [Unit Type](reference.md#cunit-64) to Hatchery (`131`), zero the three fields, then restore the original type immediately. Non-buildings and non-producing buildings then spawn their first larva right away.

```eps
function attachBroodMother(u) {
    if (canAttachBroodMother(u) == 0) return 0;  // blocks workers, hangars, production buildings...
    const origUid = wread(u + 0x64);
    wwrite(u + 0x64, 131);       // Unit Type: briefly a Hatchery
    bwrite(u + 0xCA, 0);         // spawn timer
    dwwrite(u + 0xD0, 0);        // left/top weights
    dwwrite(u + 0xD4, 0);        // right/bottom weights
    wwrite(u + 0x64, origUid);   // back to the original type in the same tick
    bwrite(u + 0xA6, 78);        // Secondary Order ID: Is Spawning Larva
    return 1;
}
```

### ③ Following larvae — they cross water and live off creep
Larvae (`35`) use the no-collision flag and scripted straight-line movement. They skip the terrain walkability check and ground pathfinding, so they cross water directly.
- The larva's default order [Idle (Larva)](reference.md#dat-orders-77) writes the mother into [Target Unit](reference.md#cunit-14) and chases it once it is more than 10 pixels away.
- The off-creep suicide check only runs when [Connected Unit](reference.md#cunit-80) is 0 or [Target Unit](reference.md#cunit-14) differs from [Connected Unit](reference.md#cunit-80). Collision-free movement does not clear [Target Unit](reference.md#cunit-14) on reaching a mother stopped off creep, so larvae stay alive off creep as long as the mother lives.
- When the mother is shot down, the engine clears both fields to 0. At the next 9-frame tick, only the off-creep larvae die; on-creep larvae survive.

### ④ Non-Zerg players — morph an Overlord first
The morph order [Unit Morph](reference.md#dat-orders-42) checks the owner's Zerg supply ([Zerg Control Available](reference.md#game-3054), [Zerg Control Used](reference.md#game-3084)), so Terran and Protoss players with 0 Zerg supply get their Zergling morph cancelled.
- The Overlord (`42`), whose [Units.dat - Supply Used](reference.md#eud-663ce8) is 0, skips this check and turns into an egg; when it hatches it provides 8 Zerg supply. After that, every other Zerg morph opens up.
- Morph a larva by writing the target (Overlord `42`, Zergling `37`) to [Build Queue 1](reference.md#cunit-98) and `42` to [Main Order ID](reference.md#cunit-4d).

## Caveats
- **Never use workers or hangar units as mothers.** SCVs (`7`), Drones (`41`) and Probes (`64`) use the spawn timer's spot as a live resource pointer, and Interceptors and Scarabs use it as a pointer to the previous unit in the same hangar. Secondary order 78 counting the timer down by 1 breaks the pointer and crashes. Block Carrier and Reaver bodies too.
- **Block production and special buildings.** The 12 production buildings such as Barracks and Gateway clash with the [Train (Normal)](reference.md#dat-orders-38) secondary order and rally handling. Silos, Nydus Canals, Pylons, resources and power-ups keep pointers or origin coordinates in the shared fields.
- **Non-Zerg buildings need the right size to spawn larvae.** They sit off creep, so for the spawn position check (10 and 32 pixels outside the collision edge) to reach an adjacent creep tile, the collision radius plus 10 pixels must exceed the building's tile radius. The Academy (`112`) clears it on all four sides and spawns reliably at the creep edge; the Bunker (`125`) only on the north side.
- **Filter cloaked, burrowed, loaded, disabled and neutral units.** Entering cloak makes the engine overwrite the secondary order with [Cloak](reference.md#dat-orders-109), and neutral P12 returns at the very start of the spawn handler. Filter with [Status Flags](reference.md#cunit-dc) and [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) and [Maelstrom Timer](reference.md#cunit-124).
- **Do not park the mother within 10 pixels of the creep edge.** The larvae's random wandering can clear their move target, and off-creep larvae may then die. No global data is written.
