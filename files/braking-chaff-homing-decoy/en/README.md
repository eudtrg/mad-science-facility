# Chaff That Lures Homing Suicide Units to a Decoy

## What the video shows
Two friendly Siege Tanks (north and south) each have a decoy beacon to their right. Enemy Spider Mines, Reaver Scarabs and Infested Terrans go after the tanks.

- `[J]` With the beacons 180 pixels away and the chaff on, all three types veer toward the beacons instead of the tanks and stop or detonate harmlessly. Tank damage is `0`.
- `[K]` With the beacons pushed out to 320 pixels, only the Spider Mine keeps getting pulled to the beacon, and the Infested Terran turns back toward the tank. Then, with the target's bit `0x02` cleared, the mine is still pulled away but the Infested Terran hits the north tank directly and destroys it (`150 HP`).
- `[L]` With the chaff off, the same suicide units hit the tanks directly.

## Concepts
```
 Friendly target (chaff on)                             Decoy position (beacon spot)
   Movement State   6           parked in place               ▲
   Movement Flags   | 0x02 | 0x04 (braking)                   │ overwrites the chaser's
   Target Pos X/Y   = decoy ──────────────────────────────────┘ destination as-is
        ▲
        │ read to predict "where a braking target will stop"
 Homing suicide units' intercept path
   Spider Mine                 predicts within 576 px of the target, ignores 0x02
   Reaver Scarab · Infested    predicts only within 256 px and with 0x02 on
```

### ① Braking prediction — suicide units head for where the target will stop
→ Concept card: [Flingy](concepts/flingy.md), [Current order](concepts/current-order.md)

When a homing suicide unit chases a target that is braking to a stop, its intercept path calls a shared predictive movement function to aim at where the target will stop. If the target's [Movement Flags](reference.md#cunit-20) has braking bit `0x04` on and its [Target Pos X](reference.md#cunit-10) / [Target Pos Y](reference.md#cunit-12) differ from its current [Position X](reference.md#cunit-28) / [Position Y](reference.md#cunit-2a), the function overwrites the chaser's destination with the target's Target Pos straight away.
- Only one of X or Y needs to differ from the current position. If both match, no prediction happens.
- The chases that take this path are the Spider Mine ([Script (Spider Mine)](reference.md#dat-orders-20)), the Scarab fired by a Reaver ([Move&Attack (Scarab)](reference.md#dat-orders-65)) and the Infested Terran ([Attack Unit (Infested Terran)](reference.md#dat-orders-134)).
- So writing a decoy position into the target's Target Pos sends the charging suicide units to that decoy position instead of the target.

### ② Range limits — 576 px for mines, 256 px plus bit `0x02` for Scarabs and Infested Terrans
The three chasers enter prediction under different conditions.
- The Spider Mine always predicts within 576 pixels (18 tiles) of the target, without looking at bit `0x02`.
- Reaver Scarabs and Infested Terrans only predict within 256 pixels (8 tiles) of the target and only while bit `0x02` of [Movement Flags](reference.md#cunit-20) is on.
- With the decoy within 256 pixels of the target, a suicide unit that reaches the decoy is still within 256 pixels of the target. So it keeps getting pulled to the decoy, never returns to the target itself, and stops in empty space, fizzles, or burrows again.
- With the decoy beyond 8 tiles, only the Spider Mine keeps getting pulled, up to the 576-pixel limit; Scarabs and Infested Terrans return to the target itself the moment they cross the limit. Clearing just bit `0x02` gives the same split.

### ③ Parking the target and releasing — only three target fields are written
Setting [Movement State](reference.md#cunit-97) to `6` parks the target in place and keeps the chaff bits and decoy position as they are. No enemy unit or global DAT byte is written, and nothing needs rewriting every frame.
- To turn it off, clear `0x06` from [Movement Flags](reference.md#cunit-20), set Target Pos back to the current position, and set Movement State back to `0`. On the next frame the engine reclassifies the unit into normal ground or air movement.

```eps
function enableBrakingChaff(u, decoyX, decoyY) {
    if (isDecoyCoordValid(u, decoyX, decoyY) == 0) return 0; // decoy != current position
    wwrite(u + 0x10, decoyX);                            // Target Pos X
    wwrite(u + 0x12, decoyY);                            // Target Pos Y
    bwrite(u + 0x20, bread(u + 0x20) | FLAG_CHAFF_PAIR); // Movement Flags | 0x06
    bwrite(u + 0x97, MSTATE_PARKED);                     // Movement State 6
    return 1;
}

function disableBrakingChaff(u) {
    bwrite(u + 0x20, bread(u + 0x20) & MASK_CLEAR_CHAFF); // & 0xF9
    wwrite(u + 0x10, wread(u + 0x28));                   // Target Pos = current position
    wwrite(u + 0x12, wread(u + 0x2A));
    bwrite(u + 0x97, MSTATE_RESET);                      // Movement State 0
    return 1;
}
```

### Turning it all off at once
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

To turn off the chaff on many targets at once, walk from [First Unit Pointer](reference.md#eud-628430) along [Next Unit](reference.md#cunit-04), and restore as above only the units with a non-zero [Main Order ID](reference.md#cunit-4d), Movement State `6`, and the wanted [Player ID](reference.md#cunit-4c).

## Caveats
- **To catch all three types, keep the decoy within 256 pixels of the target and bit `0x02` on.** Scarabs and Infested Terrans chase the target itself once they are beyond 256 pixels or bit `0x02` is off. Only the Spider Mine works out to 576 pixels.
- **Scourge are not lured.** Stock Scourge ram with the normal attack order ([Attack Unit (Normal)](reference.md#dat-orders-10)) and never call this prediction path.
- **While the chaff is on, the target's own sight drops to 0 tiles.** This is a side effect of Movement State `6`. Place other friendly vision sources such as Observers or Pylons nearby, or the area goes dark.
- **Do not put the decoy on the straight line directly opposite the enemy's approach.** A suicide unit heading for the decoy can graze the target in between and detonate. Place it to the side or ahead, off the approach line.
- **Restore all three fields together when turning it off.** Restore only the flags, Target Pos and Movement State; do not touch the unit's internal link pointers or the sprite's internal flags.
