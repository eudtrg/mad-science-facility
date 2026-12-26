# One-Frame Rapid Fire by Cutting Afterdelay

## What the video shows
- `[J]` Three Marines fire for 48 frames. The stock Marine fires every 15 frames, the cooldown-only Marine every 9 frames, and the Marine with all four fields cleared once every frame. The on-screen text is shots fired and damage.
- Given a move command mid-fire, the Marine with the no-break bit also cleared moves 136 pixels, while the one without it stays stuck in place (0 pixels). Then a Valkyrie fires rockets every 2 frames.
- `[K]` A Dragoon (1-frame cycle) and a Zealot (2-frame cycle) repeat their attack motions furiously and deal 0 damage to the target. Switching the cycle to 2 frames for the Dragoon and 3 for the Zealot makes them hit for real, fast.
- `[L]` Stopping the cut returns them to their stock attack speed shortly after.

## Concepts
```
 Clear one unit's fields every cycle
   ├─ ① Restarting the attack ── starting-attack bit + weapon cooldowns + order timer
   │                             → attack animation force-restarts, fires in the same frame
   ├─ ② No-break bit          ── clears the bit left on because nobrkcodeend is never reached, so move/stop/hold work
   └─ ③ Cycle vs pre-delay    ── cycle < pre-fire waits → fake swing
                                 cycle = pre-fire waits → fast real hits
```

### ① Restarting the attack — clear three fields together
→ Concept card: [Current order](concepts/current-order.md)

The attack order only enters its start-attack check when [Order Queue Timer](reference.md#cunit-85) is 0. So clearing only [Ground Weapon Cooldown](reference.md#cunit-55) and [Air Weapon Cooldown](reference.md#cunit-56) runs into a 9-frame wait and gets no faster.
- Adding order timer `0` and clearing bit 3 (`0x08`, starting attack) of [Movement Flags](reference.md#cunit-20) makes the attack check force the attack animation to restart from the top.
- The restarted animation's first `wait 1` is used up during the order step, and in the same frame's sprite update step `nobrkcodestart` and the weapon fire command run right away.
- No global weapon or unit table is changed, so only the chosen unit speeds up. All fields are synced, so multiplayer games do not desync.

```eps
function cutAfterdelay(u) {
    bwrite(u + 0x20, bread(u + 0x20) & 0xF7);           // Movement Flags: clear starting-attack bit
    bwrite(u + 0x55, 0);                                 // Ground Weapon Cooldown
    bwrite(u + 0x56, 0);                                 // Air Weapon Cooldown
    bwrite(u + 0x85, 0);                                 // Order Queue Timer
    dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFFFDFFF);   // Status Flags: clear no-break bit
}
```

### ② No-break bit — lets the unit take move commands again
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

In units whose attack animation wraps the shot in `nobrkcodestart` and `nobrkcodeend`, bit 13 (`0x2000`) of [Status Flags](reference.md#cunit-dc) is turned on in between. Cutting the afterdelay every time means the animation never reaches the `nobrkcodeend` near its end, so this bit stays on. In attack scripts without those two commands, such as the Dragoon's, the bit is never turned on.
- While the bit is on, the order-replacement gate refuses every move, stop and hold command from the player. As long as the attack target lives, the unit is stuck in place.
- Clearing this bit with `& 0xFFFFDFFF` on every cut releases it at once, so even mid-fire a move command breaks off the attack and the unit moves.

### ③ Cycle vs pre-delay — fake swings and real hits split
→ Concept card: [Images and iscript](concepts/iscript.md)

Units with a short wait before firing, like Marines, can be cut every frame. Units that fire multiple shots or have several `wait 1`s before firing, like Valkyries, Dragoons and Zealots, are cut every `period` frames, phase-locked from the moment the starting-attack bit or a cooldown turns on.
- Dragoons have two `wait 1`s before firing. With a 1-frame cycle they restart just before the shot and only repeat zero-damage fake swings; with a 2-frame cycle they fire rapidly.
- Zealots have three `wait 1`s. A 1- or 2-frame cycle gives fake swings; a 3-frame cycle gives rapid first-strike hits.
- Keep Valkyries at 2 frames or more.

```eps
// Each slot counts its own phase; reset it when the unit is not attacking
function cutAfterdelayPeriodic(u, period, slot) {
    if ((bread(u + 0x20) & 0x08) == 0 && bread(u + 0x55) == 0 && bread(u + 0x56) == 0) {
        phaseCnt[slot] = 0;
        return 0;
    }
    phaseCnt[slot] += 1;
    if (phaseCnt[slot] >= period) {
        phaseCnt[slot] = 0;
        return cutAfterdelay(u);
    }
    return 0;
}
```

## Caveats
- **Always clear the no-break bit too.** Without it, move, stop and hold commands are all blocked while the attack target lives, and the unit is stuck in place.
- **Units that fire multiple shots eat into the bullet list.** A Valkyrie creates two rockets per shot, so a 1-frame cut or applying it to many at once quickly drains the 100-bullet list. Keep Valkyries at a cycle of at least 2 frames and use only one or two at a time.
- **To stop, clean up the no-break bit and stop calling.** Clear the phase slot and bit 13 of [Status Flags](reference.md#cunit-dc), then stop calling; the remaining script ends by itself, the sprite's internal flags are cleaned up, and the stock attack speed returns. Marines finish within 6 frames, while Valkyries take 40 frames after the last cut and fire rockets three more times in the meantime.
- **Leave other fields alone.** Do not touch [AI Data](reference.md#cunit-134), [Order Queue Head](reference.md#cunit-74), [Elevation Level](reference.md#csprite-0d) or [Draw Flags](reference.md#csprite-0e).
