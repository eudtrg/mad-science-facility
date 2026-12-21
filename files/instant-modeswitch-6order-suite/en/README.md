# Instant Siege, Burrow and Building Lift-Off

## What the video shows
- `[J]` Stock Siege Tank on the left, one using the technique on the right. On Siege, the right tank enters siege mode in 3 ticks and fires before the left one; unsiege finishes in 1 tick and it moves off right away.
- `[K]` Zerglings, Lurkers and Drones burrow in 1 tick and surface in 3 ticks.
- `[L]` A Factory with an add-on and a Barracks lift off at once and set down the moment they reach the landing spot. The Factory detaches from its add-on and reattaches.

## Concepts
```
 Player command (stock buttons · hotkeys · Shift queue) ──▶ the switch order is set
        │
        ▼ every frame instantSwitchTick(u)
 ① Fill what the engine waits for, right in that unit's fields
      slow down, stop ── Target Pos · Waypoint · speeds · Movement Flags · Movement State
      turn            ── Current Direction = 96
      9-tick cycle    ── Order Queue Timer = 0
      done signal     ── Main Order State · Order Signal bits
        │
        ▼ the engine's own handling continues (type change · collision · tiles · turret · add-on · terrain checks)
 ② Siege 3 ticks · unsiege 1 tick   ③ Burrow 1 tick · unburrow 3 ticks   ④ Lift-off 1 tick · landing 1 tick after arrival
```

### ① Filling the waits — stop, turn, cycle, signal
→ Concept card: [Current order](concepts/current-order.md)
The six switch orders wait for a few things: the unit stopping, its facing lining up, the slow-order 9-tick cycle coming around, and the signal that an animation has finished ([Order Signal](reference.md#cunit-4f)). Fill these conditions right away, in that unit's fields only, and the engine moves on to the next step and runs its own transform, collision, tile map and add-on handling as usual.
- Stop: set [Target Pos X](reference.md#cunit-10), [Next Movement Waypoint X](reference.md#cunit-18) and [Next Target Waypoint X](reference.md#cunit-1c) to the current position, zero [Current Speed 1](reference.md#cunit-38), [Move Speed](reference.md#cunit-3c), [Move Speed On X-Axis](reference.md#cunit-40) and [Move Speed On Y-Axis](reference.md#cunit-44), clear the moving and braking bits of [Movement Flags](reference.md#cunit-20) (`& 0xF9`), and pin [Movement State](reference.md#cunit-97) at `6` so the unit does not drift on the frame it stops.
- Cycle: for the slow orders (116, 118, 74), drop [Order Queue Timer](reference.md#cunit-85) to `0` to remove the 9-tick wait.
- Signal: move [Main Order State](reference.md#cunit-4e) to the step just before completion and turn on the bit that order is waiting for in Order Signal (siege `0x01`, burrow `0x04`, lift-off/landing `0x10`).
- Commands the player gave with stock buttons and hotkeys, and the Shift queue, stay intact. No state is left in global tables, so just call one function for each target unit.

### ② Siege and unsiege — lines up the turret in one go
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
[Siege Mode](reference.md#dat-orders-98) stops, turns the body and turret to `96`, and if the building overlap check passes, switches the unit type to siege mode. Then in state `3` it waits for the turret init's 53-frame unbreakable lock and signal `0x01`.
- First tick (states 0–2): stop the unit, set [Current Direction 1](reference.md#cunit-21) and [Velocity Direction 1](reference.md#cunit-23) of the body and the turret ([Sub Unit](reference.md#cunit-70)) to `96`, and clear the turret's moving bit and the unbreakable bit (`0x2000`) in [Status Flags](reference.md#cunit-dc). The transform follows right away.
- Next tick (state 3): clear the turret's unbreakable bit again, set the turret's [Main Order Timer](reference.md#cunit-54) to `0`, and give the body's Order Signal `0x01`. The target is 2 ticks; in the demo siege finished in 3 ticks and fired before the stock tank.
- [Tank Mode](reference.md#dat-orders-99): after checking the turret exists, state `3` and signal `0x01` bring it back to tank mode in 1 tick.

```eps
// Unsiege (99): the turret must exist
if (ord == 99 && (uid == 30 || uid == 25)) {
    if (dwread(u + 0x70) == 0) return;        // Sub Unit 0 crashes the engine
    bwrite(u + 0x4E, 3);                      // Main Order State: completion step
    bwrite(u + 0x4F, bread(u + 0x4F) | 1);    // Order Signal: 0x01
}
```

### ③ Burrow and unburrow — picked out by the burrowable bit
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
Types that can burrow are picked out by the Burrowable bit (`0x00100000`) of [Units.dat - Advanced Flags](reference.md#eud-664080). Spider Mines (`13`) are excluded.
- [Burrow](reference.md#dat-orders-116): stop the unit and give state `2`, signal `0x04` and Order Queue Timer `0` together; it carries into state 3 on the same tick the burrow animation starts, and burrows in 1 tick.
- [Unburrow](reference.md#dat-orders-118): do not skip the original release steps in state 0. Keep Order Queue Timer at `0` in every state (0–3) and give signal `0x04` only in states 1 and 2; it finishes in 3 ticks.
- Lurkers (`103`) and Drones (`41`) have attack animations that do not overwrite the frame. If an attack cuts in during burrowing or unburrowing, they freeze on an underground or dirt-mound frame, so set a floor on [Ground Weapon Cooldown](reference.md#cunit-55) (Lurker `21`, Drone `10`). This also protects the Lurker's 20-frame burrow dive.

```eps
// Burrow (116): a burrowable type, not burrowed yet
if (ord == 116 && (fl & 0x10) == 0) {
    snapStop(u);
    dwwrite(u + 0xDC, (fl & 0xFFFFDFFF) | 0x1000);                 // tidy Status Flags
    bwrite(u + 0x4E, 2); bwrite(u + 0x4F, bread(u + 0x4F) | 4);    // state 2 + signal 0x04
    bwrite(u + 0x85, 0);                                           // no 9-tick cycle
    if (uid == 103 && bread(u + 0x55) < 21) bwrite(u + 0x55, 21);  // protect the Lurker dive
}
```

### ④ Building lift-off and landing — keeps the checks, drops only the waits
Targets: Command Center, Barracks, Factory, Starport, Science Facility, Infested Command Center.
- [Lift Off (Building)](reference.md#dat-orders-72) detaches the add-on and frees the tiles, then overwrites only the order field with [Is Lifting Off](reference.md#dat-orders-74), leaving state, signal and timer as they were. After checking that the building is landed ([Status Flags](reference.md#cunit-dc) `0x02`), not producing ([Build Queue 1](reference.md#cunit-98) `228`) and its secondary order is idle ([Secondary Order ID](reference.md#cunit-a6) `23`), write stop, flight speed ([Flingy Top Speed](reference.md#cunit-34) `0x100`), state `3`, signal `0x10` and Order Queue Timer `0`; 74's completion branch then runs in the same frame.
- [Land (Building)](reference.md#dat-orders-71) leaves states 0 and 1 alone. Movement, terrain and obstacle checks and tile reservation all run as usual. Only in state `2`, after the checks pass, does it finish at once with stop, state `3` and signal `0x10`, and the add-on reattaches as usual. It does not land on a spot with obstacles.

## Caveats
- **Only units you pass in are affected.** The only global table touched is [Units.dat - Advanced Flags](reference.md#eud-664080), and only for reading. Pass in just certain players or hero units and everything else stays stock. For players to use it with stock buttons and hotkeys, unlock Siege Mode (tech `5`) and Burrow (tech `11`).
- **Always check the turret before unsiege.** [Sub Unit](reference.md#cunit-70) `0` crashes the engine, so never remove this check.
- **Detect burrowing with the Burrowable bit.** Mixing it up with the Organic bit (`0x10000`) applies burrow handling to the wrong units.
- **Skip units that cannot act.** Leave alone units that are incomplete, loaded or disabled ([Status Flags](reference.md#cunit-dc) `& 0x461` not `0x001`), or that still have [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124) running.
- **Instant lift-off and landing skip the rise and descent animations.** A flying building shows its landing-leg frame (`playfram 0`) and a 42-pixel shadow offset. There is no crash and no "rock" (stray boulder graphic). On maps where that looks wrong, use `setAirBuildingsEnabled(0)` to enable only the four siege and burrow switches.
