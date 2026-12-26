# Build queue

> Five slots that hold the unit numbers a building will make, in order. A button click arrives as the same number for every player, so the queue also works as an input channel.

```
Build / morph button click ──▶ requirements pass · minerals and gas spent
                                 │
                                 ▼
   Build Queue 1–5   [ 7 | 7 | 228 | 228 | 228 ]     empty slot is 228
                       ▲
                       Build Queue Slot (front slot 0–4)
                                 │  production starts: supply spent · hidden unit → Unit beingBuilt
                                 ▼
                    done → slot set to 228, move to the next slot

Non-building hero's channel button ──▶ number enters a slot ──▶ trigger reads and clears it = skill input
```

### Five slots and the front slot
[Build Queue 1](../reference.md#cunit-98) through [Build Queue 5](../reference.md#cunit-a0) are five 2-byte slots holding unit numbers (0–227). An empty slot is `228`.
- [Build Queue Slot](../reference.md#cunit-a4) is the number (0–4) of the current front slot. The slots are used in rotation, so slot 1 is not always the front.
- Morphs use the same slots. While morphing, [Unit Type](../reference.md#cunit-64) stays the original type for a while, and the target type sits in the queue.

### When numbers go in and out
- On a button press, the requirements are checked, [Units.dat - Mineral Cost](../reference.md#eud-663888) and [Units.dat - Gas Cost](../reference.md#eud-65fd00) are spent, then the number goes in. The build command only accepts numbers 0–105.
- When production starts, supply is checked against [Units.dat - Supply Used](../reference.md#eud-663ce8), and a hidden unit is created and stored in [Unit beingBuilt](../reference.md#cunit-ec). Numbers already queued do not re-check requirements.
- When the player cancels, the engine refunds that slot's cost. When a trigger writes `228` into a slot, nothing is refunded.

### Input channel for a non-building hero
Put a build button in the hero's button set, and point the channel unit's (0–105) [Units.dat - Dat Requirement Offset](../reference.md#eud-660a70) at an always-true entry. The click arrives as a game command for every player alike and stays in a slot as a number.
- Each frame, a trigger reads Build Queue 1, runs the skill for that number, and resets that slot to `228` and Build Queue Slot to `0`.
- Turn on the Zerg bit `0x01` in the hero type's [Units.dat - Group Flags](../reference.md#eud-6637a0). A non-building unit never starts production, so no hidden unit appears, the current order is not interrupted, and the five slots become an input buffer filled in click order. When all five are full, the button hides by itself. Without the Zerg bit, clearing a slot to `228` breaks the body sprite on units like the Zealot.

## Caveats
- **Set the channel unit's minerals, gas and supply to `0`.** The cost is spent on the click, and slots cleared by a trigger are not refunded. If costs remain and slots pile up, the player can cancel to get the cost back, and the input is lost.
- **Clearing only the number lets a started production finish.** When its remaining time runs out, the hidden unit in [Unit beingBuilt](../reference.md#cunit-ec) finishes and spawns. Remove that unit too, with [Main Order ID](../reference.md#cunit-4d) `0` or `KillUnit`.
- **Writing 228 or above into a morph slot crashes the game shortly after.** Use only 0–227.
- **Build Queue Slot shares one 4-byte word with [Uniqueness Identifier](../reference.md#cunit-a5) and [Secondary Order ID](../reference.md#cunit-a6).** Mask the other fields when writing 4 bytes.
