# A Nine-Blast Ring Around a Marine

## What the video shows
On the left is a control Marine that does nothing; on the right is the Marine that fires the ring. The on-screen text shows the current look and the number of bursts.

- Pressing `[J]` sets off nine explosions in turn at the center and at eight points around the right Marine.
- Pressing `[K]` cycles the look: Yamato explosion → Recall vortex → Scanner Sweep. Pressed mid-burst, the remaining explosions use the new look.
- When the ring ends, the Marine returns to its normal idle pose.

## Concepts
```
 ① Self-targeted cast  ── cast the Disruption Web order at its own position with checks off, passing the animation number through
        │
        ▼ animation 186
 ② Spill into the next script ── with no count check, it reads past the Marine script into Scanner Sweep's Init entry
        │
        ▼
 ③ Nine-blast ring     ── sprol 380 at the center and 8 points around it; no unit or bullet slots used
        │                    each blast re-reads Sprites.dat - Image, so the look changes at once
        ▼
 ④ Back to idle        ── call the Marine's own animation 12 once and send it back to Guard
```

### ① Self-targeted cast — the Disruption Web order as a launcher
→ Concept card: [Current order](concepts/current-order.md) · [Status timers and disable checks](concepts/status-timers.md)

Order 181 ([Use Ability (Disruption Web)](reference.md#dat-orders-181)) is a slow order that runs every 9 frames, but with [Order Queue Timer](reference.md#cunit-85) at `0` it enters the common spell handler on the very next frame.
- Once at start, set order 181's [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) to `0` and [Orders.dat - Energy Technology](reference.md#eud-664e00) to `44` (no tech, zero energy). It passes the weapon target, tech and energy checks. Leave [Orders.dat - Targeting](reference.md#eud-665880) at its stock `101` (range 0 to 288).
- To fire, set order 181's [Orders.dat - Animation](reference.md#eud-664d40) to `186`, and set the Marine's [Target Pos X](reference.md#cunit-10)/[Y](reference.md#cunit-12), [Next Target Waypoint X](reference.md#cunit-1c)/[Y](reference.md#cunit-1e) and [Order Target X](reference.md#cunit-58)/[Y](reference.md#cunit-5a) all to its own [Position X](reference.md#cunit-28)/[Y](reference.md#cunit-2a). [Order Target Unit](reference.md#cunit-5c) is `0`.
- Clear moving `0x02` and cast lock `0x08` in [Movement Flags](reference.md#cunit-20), write [Main Order State](reference.md#cunit-4e) `0`, clear `0x02` in [Order Signal](reference.md#cunit-4f), write [Spell Cooldown](reference.md#cunit-57) `0` and Order Queue Timer `0`, then set [Main Order ID](reference.md#cunit-4d) to `181`.
- Casting at its own position passes the vision, range and turn checks in 0 frames, and Animation's 8-bit value (0 to 255) goes straight to the animation dispatcher.

```eps
function fireOrderAnim(u, anim) {
    bwrite(0x664D40 + 181, anim);             // order 181 in the global Orders.dat - Animation
    const pos = dwread(u + 0x28);             // Position X/Y (4 bytes at once)
    dwwrite(u + 0x10, pos);                   // Target Pos X/Y
    dwwrite(u + 0x1C, pos);                   // Next Target Waypoint X/Y
    dwwrite(u + 0x58, pos);                   // Order Target X/Y
    dwwrite(u + 0x5C, 0);                     // Order Target Unit
    bwrite(u + 0x20, bread(u + 0x20) & 0xF5); // Movement Flags: clear 0x02 and 0x08
    bwrite(u + 0x4E, 0);                      // Main Order State
    bwrite(u + 0x4F, bread(u + 0x4F) & 0xFD); // Order Signal: clear 0x02
    bwrite(u + 0x57, 0);                      // Spell Cooldown
    bwrite(u + 0x85, 0);                      // Order Queue Timer: run next frame
    bwrite(u + 0x4D, 181);                    // Main Order ID
}
```
- Before firing, check that the Marine is alive ([HP](reference.md#cunit-08), [Sprite](reference.md#cunit-0c)), that its [Unit Type](reference.md#cunit-64) is `0` or `20`, and that it is not disabled by lockdown, stasis or maelstrom.

### ② Spill into the next script — reading past the Marine script
→ Concept card: [Images and iscript](concepts/iscript.md)

The animation dispatcher does not check the animation count declared in the script header; it takes the 2 bytes at `[script buffer start + header offset + 8 + 2 × animation number]` as the run position.
- Calling `186` on the Marine script (`78`, header offset `28872`, only animations 0 to 12) reads `28872 + 8 + 372 = 29252`.
- That is exactly the Init entry (`29244 + 8 = 29252`) of the neighboring Scanner Sweep script (`81`, header offset `29244`). The Marine runs Scanner Sweep's Init.
- The Marine's shadow (image `240`) has [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) `0` in stock data, so it skips animations other than Init and Death. Only the body (image `239`) runs `186`.

### ③ Nine-blast ring — only decorative sprites are spawned
Scanner Sweep's Init runs `sprol 380` nine times over 30 frames: once at the center and at eight points about 45 to 48 pixels from the center.
- `sprol` creates no unit or bullet, only an effect sprite one level above the caster. Not a single unit or bullet slot is used.
- Each of the nine runs reads sprite `380`'s [Sprites.dat - Image](reference.md#eud-666160) at that moment. So even mid-burst, the look can change to Yamato `544` (ends after 28 frames), Recall `391` (ends after 30 frames) or stock Scanner `546` (ends after 17 frames). HD shows the change immediately too.

```eps
// Sprite 380 in the global Sprites.dat - Image table. Remaining blasts use the new look
function setRingSkin(imgId) {
    if (imgId >= 999) return 0;
    wwrite(0x666160 + 380 * 2, imgId); // 544 Yamato, 391 Recall, 546 Scanner
    return 1;
}
```

### ④ Back to idle — exit through a real animation
After the nine blasts, the Scanner Sweep script sits in a long wait loop. On frame 34, set order 181's Animation to `12` and cast once more the same way; this calls the Marine's real animation `12` (`WalkingToIdle`). Then set its current order to 3 ([Guard (Player)](reference.md#dat-orders-3)) and [Movement State](reference.md#cunit-97) to `0x0A` to return it to normal idle.
- Every 150 frames the engine redistributes every unit's Order Queue Timer. Landing on that tick can delay the cast by 1 or 2 frames, so keep writing Order Queue Timer `0` until Main Order State becomes `2`.

## Caveats
- **The data used is shared by the whole map.** Order 181's three fields and sprite `380`'s image apply to all players and unit types. Until restored, the stock Corsair's Disruption Web cast and the Scanner Sweep look change too. Run it in every player's triggers in the same frame and restore the stock values when needed.
- **Use it only on the Marine and Jim Raynor (Marine).** `186` lines up with Scanner Sweep's Init only for units using script `78`: the Terran Marine (`0`) and Jim Raynor (Marine) (`20`). Calling the same number on other units reads the wrong commands or a `0` position, leaving a rock or broken graphics.
- **Filter out Marines that cannot act.** Do not use it on Marines that are dying or have a running [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124).
- **Use only looks below `999` whose Init ends with `end`.** Sprites.dat - Image only records numbers below `999`. An image that never ends keeps its sprite from being freed and they pile up.
- **The caster's spot needs vision.** Order 181 only fires if the tile the caster stands on is visible.
