# Combat Control for P9–P11

## What the video shows
The single P1 view opens on `[H]`. Press any scene key to play that scene from the start.

- `[H]` Six P9 Marines and two Zealots face four P1 Marines and a Dark Templar. The formation is held in place. Even with enemies in Marine range, shots and kills stay at zero.
- `[J]` P9 starts in the upper lane and P10 in the lower one, both outside firing range. The two inner Marines track the cloaked Dark Templar without a detector while the others engage the front and rear ranks.
- `[K]` On the left, Storm hits and an Arbiter recalls two Zealots from off-screen. On the right, Yamato Gun, Irradiate and Spawn Broodling land in sequence. A Defiler consumes a fellow P9 Zergling and a Science Vessel locks down a Tank.
- `[L]` A moving Tank fires beside a sieged Tank. A Goliath fires at a Wraith on the move and a burrowed Lurker sends out spines. Below them, a Missile Turret shoots down a Wraith while a Scarab chases a Dragoon and detonates without a Reaver.

## Concepts
```
P3 creation -> one handoff -> P9–P11 retain ownership
                             |
                             +-- Attacks  State 0 tracking and 32-bit detection
                             +-- Spells   Aim at a point or insert a unit at cast time
                             +-- Turrets  The body moves while the subunit fires
                             +-- Scarab   Leave the hidden list before handoff and launch
```

### ① Ownership and self-alliance
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

`CreateUnit` rejects P9–P11. Create the unit on P3 and use `GiveUnits` once during spawning. The [owner](reference.md#cunit-4c) then stays at its assigned index of `8–10` through attacks, detection, casting, burrowing, turret fire and the Scarab's entire flight and explosion. On reset, call `RemoveUnit` directly on that player.

On frame 0, set the [alliance table](reference.md#game-e544) entry at `0x58D634 + p*12 + p` to `1`. Without that diagonal entry the player treats its own Zergling and Zealots as enemies, blocking Consume and Recall. Set both relations with P1 to `0` and unlock the relevant [base technologies](reference.md#game-de54) and [expansion technologies](reference.md#game-10050) in each player's row.

### ② Eight bits for sight, 32 for detection
→ Concept card: [Current order](concepts/current-order.md) · [Unit status and advanced flags](concepts/unit-flags.md)

In the [sprite visibility byte](reference.md#csprite-0c), `(1 << p) & 0xFF` is zero for all three slots. [Attack Unit](reference.md#dat-orders-10) cannot fire in [state](reference.md#cunit-4e) `1`. With an empty [strategy pointer](reference.md#cunit-134), state `0` skips that check. Reset the state each tick while refreshing the [coordinates](reference.md#cunit-58) and [target unit](reference.md#cunit-5c).

```eps
dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xF7FFFFFF);
dwwrite(u + 0x58, dwread(targetU + 0x28));
dwwrite(u + 0x5C, targetU);
bwrite(u + 0x4E, 0);
bwrite(u + 0x4D, 10);
```

The target's [detection mask](reference.md#cunit-e4) has room for all three bits, `0x100` for P9, `0x200` for P10 and `0x400` for P11. OR in each attacker's bit and keep the [recalculation timer](reference.md#cunit-91) at `30` each tick. The Dark Templar keeps its [cloak flags](reference.md#cunit-dc).

### ③ Start with a point and insert the unit at cast time
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

The point visibility check passes for Dark Swarm, EMP, [Psionic Storm](reference.md#dat-orders-142), Plague, Ensnare, Stasis Field, Disruption Web and Maelstrom. [Recall](reference.md#dat-orders-137) also needs no table edits. Give the Arbiter at the destination the coordinates of the squad to bring in.

Yamato Gun, Irradiate, Spawn Broodling, Consume, Lockdown and Restoration use a two-frame switch. On the first frame set [Use Weapon Targeting](reference.md#eud-664b00) to `1`, enable terrain bit `0x40` in [Target Flags](reference.md#eud-657998) and leave the unit pointer empty. For short-range Consume, start at the caster's own coordinates.

```eps
if (bread(caster + 0x4D) != orderId || bread(caster + 0x4E) != 2) return 0;
abortUnitSpellSwitch(orderId, savedToken);
aim(caster, targetU);
```

At cast state `2`, restore the two original values and put the unit in `+0x5C`. A Ghost fires Lockdown before the switch can happen. A Science Vessel's animation leaves time to insert the target.

### ④ Command the body and turret separately
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

Give the Tank or Goliath body [movement order 6](reference.md#dat-orders-6) and give its [turret](reference.md#cunit-70) order `10` directly. During rotation state `3`, update only the target so the turret can finish turning. Siege fire uses the same turret path.

After [Burrow](reference.md#dat-orders-116), check bit `0x10` and the cloak flags before directing the Lurker's spines. Widen weapon 29's [attack angle](reference.md#eud-656990) from `16` to `128` for the Missile Turret and restore it immediately after the kill.

### ⑤ Launch a Scarab without a Reaver
→ Concept card: [Temporary unit type swap](concepts/type-swap.md) · [Unit linked lists and free pool](concepts/unit-lists.md)

Set bit `2` in the Scarab's [availability flags](reference.md#eud-661518), create it on P3 and restore the flags in the same tick. It stays on the [hidden list](reference.md#eud-628428) until [order 97](reference.md#dat-orders-97) brings it into play. On the next tick, briefly swap its [type](reference.md#cunit-64) from `85` to `0` and back to complete the spawn handoff. Start pursuit with [order 65](reference.md#dat-orders-65) only after confirming P9 ownership.

## Caveats
- Strategic scripts can crash the game on P9–P11. Shared triggers manage targets and orders. P1 sends scene keys through the alliance bits for empty slots P6–P8.
- DAT edits affect the entire map. Restore saved values on interruption and reset. Leave the turret alone while a Tank transforms.
- To keep the comparison brief, the infantry targets start with 20 health and the Dark Templar also starts with 20 shields. Only `[L]` uses an off-screen P1 Vessel to show the burrowed Lurker.
- Kills by extended slots do not increase their kill score. The display counts [victim deaths](reference.md#game-b274).
