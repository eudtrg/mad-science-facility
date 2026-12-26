# Transports That Fire Like Flying Bunkers

## What the video shows
On the left, a stock Dropship (6 Marines + 2 Ghosts). On the right, a formation with this technique: a Dropship (6 Marines + 2 Ghosts), a Shuttle (6 Marines + 2 Firebats) and an Overlord (4 Marines + 4 Ghosts).

- The left Dropship flies back and forth over enemies without firing a shot; the right formation shoots Zerglings, Mutalisks and an Overlord while flying.
- While the right formation flies west, it turns and fires at enemies that appear to the east.
- When the Dropship lands and unloads, the infantry walk away at their normal speed without sliding.

## Concepts
```
 ① Bunker guard order  ── with current order 5, a loaded soldier enters the fire handler while hidden
        │
 ② Bunker bit off      ── leaving the bunker bit off skips the muzzle flash lookup (crash)
        │
        ▼ every frame
 ③ Flying snap         ── hidden soldier uses flying movement at extreme speed to stick to the transport
        │
 ④ Hold before firing  ── pinned in place for 1-2 frames before a shot, it can turn to face targets behind
        │
        ▼ on unload
 ⑤ Unload restore      ── movement fields the engine leaves alone go back to stock walking values
```

### ① Bunker guard order — infantry keep firing inside the transport
→ Concept card: [Current order](concepts/current-order.md), [Transport slots and subunits](concepts/transport-and-subunits.md)

Units inside transports and bunkers go into the hidden list and are processed separately every frame. A soldier loaded into a transport normally drops to an idle order, but in that hidden branch [Guard (Bunker)](reference.md#dat-orders-5) (order 5) alone skips the "is it in a bunker" demotion step and goes straight to the fire handler. Put `5` into a loaded soldier's [Main Order ID](reference.md#cunit-4d) once and it keeps firing until it unloads or dies.
- Setting [Order Queue Timer](reference.md#cunit-85) to `0` makes it check for a shot right away instead of waiting for the 9-frame cycle.
- Every field used belongs to that one passenger, so no global DAT changes. Apply it only to passengers of the transports you choose.

```eps
function armGunshipPassenger(u) {
    bwrite(u + 0x4D, 5);              // Main Order ID: Guard (Bunker)
    bwrite(u + 0x85, 0);              // Order Queue Timer: check now
    bwrite(u + 0x97, 7);              // Movement State: flying
    bwrite(u + 0x27, 1);              // Flingy Movement Type
    bwrite(u + 0x22, SNAP_TURN);      // Flingy Turn Radius: 127
    dwwrite(u + 0x34, SNAP_SPEED);    // Flingy Top Speed: 0x10000
    dwwrite(u + 0x38, SNAP_SPEED);    // Current Speed 1
    dwwrite(u + 0x3C, SNAP_SPEED);    // Move Speed
    wwrite(u + 0x48, SNAP_ACCEL);     // Flingy Acceleration: 0x7FFF
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFDFFFF); // clear 0x20000
}
```

### ② Bunker bit off — skips the muzzle flash lookup
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

The bunker bit `0x20` in [Status Flags](reference.md#cunit-dc) is deliberately left off. Only when that bit is on does the fire handler look up the attack overlay coordinate table of the carrier's image to show the bunker muzzle flash. Dropships, Shuttles and Overlords have an empty table there, so with it on, the game crashes the moment the passenger starts its attack. With `0x20` at `0`, the muzzle lookup is skipped entirely and the bullet fires safely. The loaded state stays marked by the transport bit `0x40`.

### ③ Flying snap — the hidden soldier follows the transport
→ Concept card: [Flingy](concepts/flingy.md)

Range checks and the bullet's origin read the coordinates on the [Sprite](reference.md#cunit-0c) side, not [Position X](reference.md#cunit-28) and [Position Y](reference.md#cunit-2a). The movement fields are changed so the engine itself moves the hidden soldier's sprite as well.
- With [Movement State](reference.md#cunit-97) at `7` (flying), coordinates are updated along the flying path even while hidden.
- Set [Flingy Movement Type](reference.md#cunit-27) to `1`; [Flingy Top Speed](reference.md#cunit-34), [Current Speed 1](reference.md#cunit-38) and [Move Speed](reference.md#cunit-3c) to `0x10000` (256 pixels per tick); and [Flingy Acceleration](reference.md#cunit-48) to `0x7FFF`. Every frame, write the transport's position to [Target Pos X](reference.md#cunit-10)/[Target Pos Y](reference.md#cunit-12) and [Next Movement Waypoint X](reference.md#cunit-18)/[Next Movement Waypoint Y](reference.md#cunit-1a). The soldier snaps onto the transport each frame.
- Set [Flingy Turn Radius](reference.md#cunit-22) to `127`, the signed 8-bit maximum. It can turn a full circle in one frame.

### ④ Hold before firing — targets behind are faced in one frame
While flying, if the movement target differs from the current position, the soldier only faces the transport's heading and skips turning toward its target. So for just the 1-2 frames right before a shot, the movement target is pinned to the soldier's own position. Thanks to turn radius `127`, it faces even a target directly behind in one frame, fires, then snaps back onto the transport the next frame.
- "Right before a shot" means: [Order Target Unit](reference.md#cunit-5c) is set, [Order Queue Timer](reference.md#cunit-85) is `0`, [Ground Weapon Cooldown](reference.md#cunit-55) is `1` or less, bit `8` of [Movement Flags](reference.md#cunit-20) is off, and the soldier is within 20 pixels of the transport.

```eps
if (dwread(u + 0x5C) != 0 && bread(u + 0x85) == 0
    && bread(u + 0x55) <= 1 && (bread(u + 0x20) & 8) == 0
    && dx <= AIM_HOLD_MARGIN && dy <= AIM_HOLD_MARGIN) {
    wwrite(u + 0x18, ux); wwrite(u + 0x1A, uy);   // pin in place -> turn and fire
} else {
    wwrite(u + 0x18, tx); wwrite(u + 0x1A, ty);   // normally: snap to transport
    dwwrite(u + 0x38, SNAP_SPEED);
    dwwrite(u + 0x3C, SNAP_SPEED);
}
```

### ⑤ Unload restore — protect the air repulsion grid and walk again
If a ground soldier runs movement state `7` with `0x20000` on in [Status Flags](reference.md#cunit-dc), it registers itself in the repulsion grid that pushes air units apart and shoves the transport away. Worse, being a ground unit, it is not removed from the grid when it dies or unloads, so the entry lingers. Keeping `0x20000` off while loaded blocks grid access at the entrance.
- On unload, the engine restores the order, hidden state, movement state and `0x20000`, but leaves the movement type and speed fields as they are. Left alone, the soldier slides across the ground at extreme speed.
- So on the frame `Status Flags & 0x60` becomes `0`, restore the stock walking values shared by all nine allowed soldiers: [Flingy Movement Type](reference.md#cunit-27) `2`, [Flingy Turn Radius](reference.md#cunit-22) `40`, [Flingy Top Speed](reference.md#cunit-34) `1`, [Flingy Acceleration](reference.md#cunit-48) `1`, and the speed fields ([Current Speed 1](reference.md#cunit-38), [Move Speed](reference.md#cunit-3c), [Move Speed On X-Axis](reference.md#cunit-40), [Move Speed On Y-Axis](reference.md#cunit-44)) `0`.

## Caveats
- **Only nine soldiers fire.** The bunker guard fire handler only lets through Marine (`0`), Jim Raynor (Marine) (`20`), Firebat (`32`), Gui Montag (`10`), Ghost (`1`), Sarah Kerrigan (`16`), Samir Duran (`99`), Alexei Stukov (`100`) and Infested Duran (`104`). Other units such as Zealots and SCVs return without firing.
- **Dropships, Shuttles and Overlords all work.** Non-building transports do not restrict the passenger's race, so all three carry Terran infantry for the same player. Overlords need the transport upgrade (Ventral Sacs) finished before they load.
- **No bunker range bonus and no Firebat flames.** With the bunker bit off, the bunker's +64-pixel range bonus does not apply. Marines and Ghosts show hit sparks and gunfire sounds at the target normally, but Firebats, being hidden sprites, deal their three-hit splash damage and play the flame sound with no flame graphic.
- **Never write `0` to the turn radius.** The game crashes on a frame within 32 pixels of the destination where the heading is off. Use only `127` while loaded and `40` after unloading.
- **Never turn on the bunker bit `0x20`.** Transports have no muzzle coordinate table, so the game crashes the moment the passenger starts its attack. The nine allowed soldiers have every attack animation they need, so no rock appears, and if a transport is shot down mid-fire the engine cleans up its passengers normally.
