# Blinded Turrets Rooted in Place

## What the video shows
- `[J]`: Sight around the front-line Marines and Siege Tanks goes dark at once, and spamming move, attack-move or hold does not budge them by a single pixel. When an allied Vulture moves up and lights the enemies, they turn in place and fire together.
- `[K]`: On the left, a Science Vessel with this technique; on the right, a Vessel hit by Optical Flare. The left has 0 tiles of sight, the right keeps 2. When an allied Marine walks near a cloaked Wraith, only the left Vessel reveals it and it gets shot down; the right one fails to detect.
- `[L]`: A Vulture and a Siege Tank freeze their facing, turret included. Restoring brings back sight, movement and rotation within one frame.

## Concepts
```
 ① One movement-state byte ── write 3, 4 or 6 to Movement State and 1 to the fog counter
        │
        ▼ next frame, movement processing on a fog recompute pass
 ② Sight repaint blocked   ── only the 3/4/6 branches clear the temporary "repaint sight" mark to 0 → 0 tiles
        │
        ▼ every frame
 ③ Rooted but turning      ── 3 snaps only the move destination back to the current position and keeps aim rotation
        │                     6 also skips the turn step, so facing freezes too
        ▼
 ④ Detection unchanged     ── the blind slot is untouched, so a detector detects at its original radius
```

### ① One movement-state byte — three values to pick from
Write one value to the target unit's [Movement State](reference.md#cunit-97). Not a single byte of Units.dat changes, so other units of the same type are unaffected.
- `3`: originally reserved for turret subunits. Use it on moving units such as Marines, Siege Tanks in tank mode and Science Vessels. They get 0-tile blindness, rooting, 360-degree turning fire, and keep detection at the original radius.
- `4`: for ground buildings and sieged tanks. Gives 0-tile blindness and rooting.
- `6`: 0-tile blindness and rooting, plus frozen facing for both body and turret.
- `0`: reclassified as a normal movement state; sight, movement and rotation come back.

After writing the value, write `1` to [Fog of War Update Counter](reference.md#eud-51ce98) in a synced section. Fog is repainted at the start of the next frame, so the blackout and the restore show up at once.

### ② Sight repaint blocked — only 3, 4 and 6 clear the sight mark
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

Each frame, unit movement processing sets a temporary "repaint sight" mark to `1` whenever a fog recompute pass opens (about every 100 frames, or the frame after `1` is written to the counter), then enters the movement-state branch.
- Only the movement-state 3, 4 and 6 branches immediately overwrite that mark with `0`.
- So the sight-reveal call that follows movement processing is always skipped, and the unit reveals no tiles at all: 0-tile blindness.

### ③ Rooted but turning — it does not move, but turns and fires
→ Concept card: [Flingy](concepts/flingy.md)

- Movement state 3 snaps only the move destination and the next move waypoint back to the current position every frame. Move or attack-move orders do not shift it by one pixel.
- The attack aim point stays, and the facing-rotation step still runs. So it turns a full 360 degrees and fires at enemies that come into allied sight.
- Movement state 6 returns right after clearing the sight mark, without running the rotation step. Facing and movement are both locked.

### ④ Detection unchanged — how it differs from Optical Flare
Cloak detection checks that the detector's [Blind State](reference.md#cunit-123) is `0`, and if the target tile is open in allied sight, it updates [Visibility Status](reference.md#cunit-e4) using the detector's original sight radius.
- [Optical Flare](reference.md#dat-techdata-30) sets the blind slot. The 2 tiles of sight underfoot remain, and detection turns off.
- Movement state 3 does not touch the blind slot. Once a spotter lights the cloaked enemy's tile, a 0-tile-blind [Terran Science Vessel](reference.md#dat-units-9) detects it right away at its original 10-tile radius.

### Freezing the turret and restoring
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

For units with a [Sub Unit](reference.md#cunit-70), like Siege Tanks and Goliaths, setting only the body to `6` leaves the turret turning. Write it to both body and turret, and when restoring, write `0` to both and set the fog counter to `1`.

```eps
function applyFullFreezeBlackout(u) {
    bwrite(u + 0x97, 6);                    // Movement State: blind + rotation frozen
    const sub = dwread(u + 0x70);           // Sub Unit (turret)
    if (isAliveUnit(sub) == 1) bwrite(sub + 0x97, 6);
}

function restoreMovementAndVision(u) {
    bwrite(u + 0x97, 0);                    // reclassify as normal movement
    const sub = dwread(u + 0x70);
    if (isAliveUnit(sub) == 1) bwrite(sub + 0x97, 0);
    dwwrite(0x51CE98, 1);                   // fog recompute next frame (synced sections only)
}
```

## Caveats
- **The fog counter is shared by every player.** Write `1` to [Fog of War Update Counter](reference.md#eud-51ce98) only in synced triggers that run on every client in the same frame.
- **The engine resets the movement state to `0` at certain moments.** Siege and tank mode transforms ([Siege Mode](reference.md#dat-orders-98), [Tank Mode](reference.md#dat-orders-99)), burrowing and unburrowing ([Burrow](reference.md#dat-orders-116), [Unburrow](reference.md#dat-orders-118)), building landing and lift-off ([Land (Building)](reference.md#dat-orders-71), [Lift Off (Building)](reference.md#dat-orders-72)), loading into and unloading from transports and Bunkers, and `MoveUnit`. Do not rewrite it while those transform orders are running; once they finish, write the movement state again together with `1` to the fog counter. `MoveUnit` repaints sight directly right after moving, so do not skip it there.
- **Do not use a status bit to freeze rotation.** Leave [Status Flags](reference.md#cunit-dc) bit 25 alone when freezing the body's facing. The engine sets that bit on its own for turrets that align while idle.
- **Infantry may not freeze completely.** Infantry like Marines whose idle iscript has random turning (`turnrand`) let the iscript change [Current Direction 1](reference.md#cunit-21) directly, bypassing movement processing. Full facing freeze is only certain on mechanical units without idle random turning, such as Vultures, Siege Tanks and their turrets.
