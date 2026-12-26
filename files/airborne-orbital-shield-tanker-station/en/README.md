# A Flying Shield Battery That Recharges Terran and Zerg Fleets

## What the video shows
In the south is the tanker, which looks like a Science Facility; across a deep space chasm to the north are a Battlecruiser, a lifted Starport and a Mutalisk with depleted shields, plus a stock Wraith. There is no Pylon on screen. The on-screen text is the tanker's energy and each ship's shields.

- The tanker is right-clicked across the chasm to the fleet.
- Using Recharge Shields from the command card on the middle of the fleet, the Battlecruiser, Starport and Mutalisk receive recharge beams at the same time and their shields fill. The stock Wraith in the same area stays at 0 shields.
- `[J]` drains the shields again, and after `[K]` the fleet follows the tanker and gets recharged again.

## Concepts
```
 Four fields for the Shield Battery (172)        Two fields for each recharge target
   Graphics (Flingy ID) → lifted-building flingy    Has Shields → 1
   Advanced Flags → air, move, cast; no building/power   Group Flags → Protoss bit only
   Elevation Level → 12
   Right-click Action → 1
        │                                          │
        ▼                                          ▼
 ① A battery that flies   ── switch to a flingy with both movement and work animations
 ② Power and right-click  ── stays powered without Pylons, right-click move and recharge still work
 ③ Recharge check         ── has shields + judged Protoss, so the stock recharge beam fires as is
```

### ① A battery that flies — lifts the battery itself
→ Concept card: [Flingy](concepts/flingy.md)

The area recharge search ([Recharge Shields (Global)](reference.md#dat-orders-67)) and the follow-to-recharge flow ([Follow](reference.md#dat-orders-49) → [Recharge Shields (Unit)](reference.md#dat-orders-66)) both hard-code the battery type as `172`. So instead of borrowing another unit, the Shield Battery itself is made to fly.
- Set the battery's [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) to `107` (the Science Facility flyer).
- Of all 398 stock scripts, only seven, those of the six liftable Terran buildings and the Infested Command Center, have both the in-flight movement animations (walking `11`, walking-to-idle `12`) and the work animations (`19`, `20`) called by the recharge secondary order ([Shield Battery Is Recharging](reference.md#dat-orders-68)). Using only these seven flyers avoids freezes and rocks while moving and recharging.

### ② Power and right-click — plugs the hole left by clearing the building bit
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Set the battery's [Units.dat - Advanced Flags](reference.md#eud-664080) to `0x4C200004`, clearing the building and Pylon-power bits and setting the air, movement and spellcaster bits. The power update skips this unit, so it does not shut down on a front line with no Pylons.
- With the building bit off, the command input's "ground-building-only recharge shortcut" also turns off. The stock right-click value `0` would then drop both move and recharge commands, so set [Units.dat - Right-click Action](reference.md#eud-662098) to `1`.
- Set [Units.dat - Elevation Level](reference.md#eud-663150) to `12` to draw it on the air layer and clear the ground collision bit.

```eps
function enableAirborneTanker(flingyId) {
    if (isSafeTankerFlingy(flingyId) == 0) return 0;       // seven liftable buildings only
    if (hasValidFlingyDwordNeighbors() == 0) return 0;
    // (back up the four stock values once)
    bwrite(UNITS_FLINGY_ID + 172, flingyId);
    dwwrite(UNITS_FLAGS + 172 * 4, 0x4C200004);            // air, move, cast; no building/power
    bwrite(UNITS_ELEVATION + 172, 12);
    bwrite(UNITS_RIGHTCLICK + 172, 1);
    return 1;
}
```

### ③ Recharge check — only shields and Protoss status are checked
→ Concept card: [Current order](concepts/current-order.md)

The engine's rechargeable check requires both the target's [Units.dat - Has Shields](reference.md#eud-6647b0) and a Protoss result from [Units.dat - Group Flags](reference.md#eud-6637a0), which checks the Zerg bit first.
- Turn Has Shields on for Terran and Zerg targets, clear their Zerg and Terran bits, then set the Protoss bit `0x04`.
- The 2:1 energy conversion and the stock recharge beam ([Recharge Shields (Unit)](reference.md#dat-orders-66) → [Harvesting Interrupted - Recharge Shields](reference.md#dat-orders-91)) then run unchanged.
- A lifted Terran Starport ([Lift Off (Building)](reference.md#dat-orders-72) → [Is Lifting Off](reference.md#dat-orders-74)) has its ground-building bit cleared and its movement bit set, so it recharges like any air fleet unit.
- Giving fleet units a [Follow](reference.md#dat-orders-49) targeting the battery makes the engine check the recharge conditions when Follow starts and switch them straight to [Recharge Shields (Unit)](reference.md#dat-orders-66), which moves them up to the battery to recharge. If the battery has 0 energy or a unit's shields are already full at that moment, that unit stays on Follow without recharging.

```eps
function enableCrossRaceShieldTarget(uid) {
    if (uid >= 228 || uid == 73 || uid == 85) return 0;    // no Interceptor or Scarab
    const oldGroup = bread(UNITS_GROUPFLAGS + uid);
    bwrite(UNITS_HAS_SHIELD + uid, 1);
    bwrite(UNITS_GROUPFLAGS + uid, (oldGroup & 0xF8) | 0x04); // Protoss bit only
    return 1;
}
```

### Why all six fields are needed
- Without the **flyer**, the stock battery flingy (`64`) has a top speed of 0 and cannot move, and its script (`183`) has no walking animation, so a move order produces a rock at once.
- Without the **advanced flags**, it spawns as a ground building that cannot move, and outside Pylon range it shuts off at once, locking the recharge button.
- Without the **elevation**, the stock `4` sets the ground collision bit at spawn, so the floating battery blocks ground unit paths and is hidden under the terrain layer.
- Without the **right-click action**, both right-click movement and the recharge command are ignored.
- Without **Has Shields**, the first step of the recharge check rejects Terran and Zerg targets, so both the area search and follow recharge fail.
- Without the **Protoss bit**, Terran and Zerg races are rejected. In particular, if the Zerg bit (`0x01`) is not cleared, the Zerg result wins first and Mutalisks are not recharged.

## Caveats
- **All six fields apply to every player and every unit of those types.** Terran and Zerg units given the Protoss bit use Protoss supply (Psi) when newly created. Provide Psi with off-screen Pylons or similar.
- **Change them before any battery exists.** Flingy and elevation values are copied when a unit is created, so set them before making Shield Batteries.
- **Use only the seven liftable building flyers:** `17` (Infested Command Center), `91` (Barracks), `94` (Command Center), `97` (Factory), `107` (Science Facility), `110` (Starport) and `111` (Engineering Bay). Regular air unit flingies lack the work animations (`19`, `20`). Also check that the 4 bytes of [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) for the four types starting at the Shield Battery (`172`–`175`) are all below 209.
- **Some units must not be recharge targets.** Leave out the Interceptor (`73`) and Scarab (`85`), which the engine blocks, and the sieged Siege Tank (`30`), which has no movement animation.
