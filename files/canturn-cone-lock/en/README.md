# A 45-Degree Forward Firing Cone

## What the video shows
- `[J]`: Enemies walk past the sides and backs of a Marine on hold and a Marine on patrol without being shot, until they enter the 45 degrees in front, when the Marines fire at once.
- `[K]`: The left tank only has the bit turned off, so its turret still swings around to fire. The right tank's turret is fixed to the hull and fires only after the hull turns to aim; when its target slips out of the cone, it picks up another target in front.
- `[L]`: A Photon Cannon facing east ignores attacks coming from behind on the west and fires only at ground and air targets to the east.

## Concepts
```
                Status Flags 0x10000 (may turn around to attack)
                          │ turned off
                          ▼
 ① Angle gate          ── if facing vs. target bearing > Attack Angle, do not fire
                          (stock infantry, tank and Goliath ground weapons are 16 → 22.5° each side, 45° total)
                          │ but turrets and towers
                          ▼
 ② Movement state lock ── turrets (state 3) and towers (state 5) keep turning without checking the bit
                          → also write Movement State: 0 for turrets, 2 for towers
                          │
                          ▼
 ③ Fixed turret        ── the locked turret follows the hull's facing
 ④ Clear the stall     ── reset Attack (Subunit) stuck on an out-of-cone target to Guard (Subunit)
```

### ① Angle gate — with the turn bit off, nothing outside the cone gets shot
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
- `0x10000` (bit 16) in a unit's own [Status Flags](reference.md#cunit-dc) means it may turn around to attack. Stock units have it on, so they turn 360 degrees to fire at any enemy in range.
- Turning this bit off brings the engine's angle check to life. Auto-acquire, when the bit is 0, compares the short angle between the current facing [Current Direction 1](reference.md#cunit-21) and the target's bearing with [Weapons.dat - Attack Angle](reference.md#eud-656990), and does not pick targets outside the cone. Firing in place refuses to fire when the angle exceeds the limit and the bit is 0; with the bit on it turns instead.
- For units with turrets, the turret subunit is the attacker, so the turret's bit is what counts.
- Stock ground weapons for infantry, tanks and Goliaths already have an angle of 16 (22.5 degrees each side, 45 total), so the cone appears without touching any global table. Facing uses 256 steps: 0 is north, 64 east, 128 south, 192 west.
- Mobile units only need the bit turned off. Their can-move state stays, so [Hold Position (Normal)](reference.md#dat-orders-107) guards and [Patrol (Normal)](reference.md#dat-orders-152) patrols keep working.

```eps
function lockMobileCone(u) {
    if (canApplyConeLock(u) == 0) return 0;                 // reject anti-air-only units and Lurkers
    if (getTurretSubunit(u) != 0) return lockTurretCone(u); // turreted units go to ③
    if ((dwread(u + 0xDC) & 0x00000002) != 0) return 0;     // skip grounded buildings
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFEFFFF);       // clear only the turn-to-attack bit
    return 1;
}
```

### ② Movement state lock — the bit alone does not stop turrets and towers
- A turret subunit enters movement state 3 as soon as it is created, and defensive buildings enter movement state 5. Both states turn the facing 360 degrees toward the target position every frame without rechecking the turn bit. So with only the bit off, turrets and towers still swing around in combat.
- Always write [Movement State](reference.md#cunit-97) as well: `0` for turrets (it safely moves to state 2 on the next tick), and `2` directly for building towers.
- While writing, also set the direction fields and the move target and waypoint coordinates to the current facing and position, so it does not turn back toward a leftover target.

### ③ Fixed turret — the hull must turn to aim
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
- On the turret that a tank or Goliath's [Sub Unit](reference.md#cunit-70) points to, clear the bit and write movement state `0` together, and align its facing with the hull. On the next frame the turret's movement state moves to 2 and it stops turning on its own.
- In this state, if the turret's facing matches the hull, the host's movement update copies the hull's turning straight into the turret's facing and sprite while there is no target. The turret stays fixed to the hull and turns with it, making an assault gun that aims only by turning the hull.
- [Siege Mode](reference.md#dat-orders-98) and [Tank Mode](reference.md#dat-orders-99) wait for the turret to finish turning before transforming, and overwrite the advanced flags with their original values at the moment of transformation. So release the lock during the transformation and reapply it once right after it finishes.

```eps
function lockTurretCone(tank) {
    const sub = getTurretSubunit(tank);
    if (sub == 0) return 0;
    const hullDir = bread(tank + 0x21);
    bwrite(sub + 0x21, hullDir);   // align the turret with the hull (other direction fields too)
    // ... set move target and waypoint coordinates to the turret's position
    dwwrite(sub + 0xDC, (dwread(sub + 0xDC) & 0xFFFEFFFF) | 0x02000000); // clear turn bit, aligned mark
    bwrite(sub + 0x97, 0);         // movement state 0 → locks to 2 on the next tick
    return 1;
}
```

### ④ Clear the stall — turret orders stuck on targets outside the cone
→ Concept card: [Current order](concepts/current-order.md)
- The turret's [Attack (Subunit)](reference.md#dat-orders-22) only checks whether the target left range, and does not release the order when it cannot fire because of the angle. If the target moves outside the cone, the turret stays stuck forever.
- If the turret's order is this one and the target is dead or outside the cone, clear [Order Target Unit](reference.md#cunit-5c) to `0` and set [Main Order ID](reference.md#cunit-4d) back to [Guard (Subunit)](reference.md#dat-orders-4). It then picks up a new target in front.
- Whether a target is outside the cone is computed in triggers: get the 256-step bearing from the two units' positions and compare its difference from the current facing with the angle limit.

```eps
function resetStalledTurret(tank) {
    const sub = getTurretSubunit(tank);
    if (sub == 0 || bread(sub + 0x4D) != 22) return 0;
    const tgt = dwread(sub + 0x5C);
    if (tgt == 0 || isAliveUnit(tgt) == 0 || isOutsideCone(sub, tgt) == 1) {
        dwwrite(sub + 0x5C, 0);    // clear the target
        bwrite(sub + 0x4D, 4);     // Guard (Subunit)
        bwrite(sub + 0x4E, 0);
        return 1;
    }
    return 0;
}
```

### A Photon Cannon that guards one direction
A stock Photon Cannon has an angle of 128 (360 degrees), so the angle gate does nothing. Reduce both the ground weapon `80` and air weapon `81` in [Weapons.dat - Attack Angle](reference.md#eud-656990) to `16`, then clear the cannon's bit and write [Movement State](reference.md#cunit-97) `2` together while setting its facing. It then fires only within 45 degrees of that facing and is helpless against enemies from behind. Other building weapons can be narrowed the same way.

## Caveats
- **Do not use it on anti-air-only units or Lurkers.** Auto-acquire's angle check ignores the air weapon and indexes the weapon table directly through [Units.dat - Ground Weapon](reference.md#eud-6636b8). Anti-air-only units whose ground weapon is 130 (none), such as the Missile Turret (`124`), Spore Colony (`144`), Valkyrie (`58`), Corsair (`60`), Scourge (`47`) and Devourer (`62`), read the 0 past the end of the table and get an angle of 0 (about 0.7 degrees each side), so they almost never fire. The Lurker (`103`) overwrites its facing toward the target inside the angle check and simply bypasses the cone.
- **Write the bit and the movement state together for turrets and towers.** With only the bit off, movement states 3 and 5 keep turning the facing and no cone forms.
- **The Photon Cannon angle is shared by every player.** Guards and fixed turrets touch no global table, but the angles of weapons `80` and `81` apply to every player's Photon Cannons. Reducing only the ground weapon leaves air targets able to be shot from behind, so reduce both and restore `128` when done.
- **Release the lock during siege transformations.** A locked turret cannot finish the turn that precedes the transformation, and the flags are overwritten back to the originals when it finishes. Lock it again right after the transformation ends.
