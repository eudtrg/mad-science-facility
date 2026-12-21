# Spells, Turrets, Lurkers and Scarabs for P9–P11

## What the video shows
P9 units on the left, P1 targets on the right, across two scenes.

- `[J]` spell scene: a P9 High Templar drops a Psionic Storm, and a Battlecruiser, Science Vessels, a Queen and a Defiler land Yamato, Irradiate, Spawn Broodling, Consume and Lockdown on their targets. The stock Ghost's Lockdown misses, and an Arbiter recalls two Zealots from off-screen.
- `[K]` turret scene: a Tank drives forward while only its turret turns and fires, a Siege Tank shells, and a Goliath shoots a Wraith on the move. A burrowed Lurker fires spines and a Missile Turret shoots down a Wraith.
- Lower in the same scene, a Scarab spawned on its own with no Reaver chases a Dragoon and explodes.

## Concepts
```
 ① Fix self-alliance  ── P9–P11 start out hostile to themselves → set the diagonal cells to 1
        │
        ├─▶ ② Point spells and Recall ── the point vision check is out of the 8-bit range, so it always passes
        ├─▶ ③ Two-frame target swap   ── T-1: enter as if targeting ground → T: insert the target unit in the cast state
        ├─▶ ④ Turrets and Lurkers     ── give attack orders directly to turret subunits and burrowed Lurkers
        └─▶ ⑤ Standalone Scarab       ── pull it out of the hidden list, swap its type briefly, hand over, launch
```

### ① Fix self-alliance — do this first, on frame 0
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

Game initialization fills only the self cells of players 0–7 in [Player Alliances](reference.md#game-e544) with `1` (allied) and leaves the P9–P11 diagonal cells (`8×12+8`, `9×12+9`, `10×12+10`) at `0`. In other words, P9–P11 are hostile to themselves.
- Write `1` to these cells on frame 0, or spells that target allies such as Consume and Recall will not work. In the same place, write `0` (hostile) to the two cells with the opposing player.
- Unlock techs for the chosen player (P9 in the demo) at the same time. [SC Technologies Researched (0-23)](reference.md#game-de54) has 24 bytes per player and [BW Technologies Researched (24-43)](reference.md#game-10050) has 20. Write `1` for 11 SC techs (Lockdown, EMP, Spider Mines, Irradiate, Yamato, Spawn Broodling, Plague, Consume, Psionic Storm, Recall, Stasis) and 2 BW techs (Restoration, Lurker).
- P9–P11 units can be removed with `RemoveUnit` aimed directly at that player.

### ② Point spells and Recall — cast into the black fog with no table edits
→ Concept card: [Current order](concepts/current-order.md)

The point vision check in the shared spell handler inverts the 8-bit vision byte and tests the `1 << player` bit, and for players 8–10 that bit lies outside the byte, so the check always passes. So the eight point spells, Dark Swarm, EMP, Psionic Storm, Plague, Ensnare, Stasis, Disruption Web and Maelstrom (the demo uses [Use Ability (Psionic Storm)](reference.md#dat-orders-142)), land on a point in the black fog without changing any DAT. [Use Ability (Recall)](reference.md#dat-orders-137) has neither a vision check nor a player-limit check.
- Write the point to [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), `0` to [Order Target Unit](reference.md#cunit-5c), and the spell order to [Main Order ID](reference.md#cunit-4d) along with [Main Order State](reference.md#cunit-4e) `0`.
- Fill [Energy](reference.md#cunit-a2) with `51200` (200), set [Spell Cooldown](reference.md#cunit-57) and [Order Queue Timer](reference.md#cunit-85) to `0`, and clear `0x08000000` in [Status Flags](reference.md#cunit-dc).

### ③ Two-frame target swap — lands unit-target spells past the vision wall
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

The six unit-target spells ([Use Ability (Yamato Gun)](reference.md#dat-orders-113), [Use Ability  (Lockdown)](reference.md#dat-orders-115), [Use Ability (Spawn Broodling)](reference.md#dat-orders-121), [Use Ability (Irradiate)](reference.md#dat-orders-143), [Use Ability (Consume)](reference.md#dat-orders-145), [Use Ability (Restoration)](reference.md#dat-orders-180)) are cast over two ticks.
- **T-1**: set that order's [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) to `1`, turn on `0x40` (terrain allowed) in [Weapons.dat - Target Flags](reference.md#eud-657998) for the weapon the order uses ([Orders.dat - Targeting](reference.md#eud-665880)), and give the order with target unit `0`. Since it looks like a ground target, it gets past the vision wall and moves into the cast state (Main Order State `2`) on tick T.
- **T**: as soon as a trigger in the same tick sees state `2`, it puts the target into Order Target Unit and restores both DAT cells. When the animation then fires the spell, it takes a launch path with no vision check, and it hits.
- Short-range spells (Consume's weapon 61 has 16 pixels) get caught on the target's collision radius when the center distance is measured with no target. If [Weapons.dat - Maximum Range](reference.md#eud-657470) is 32 or less, enter at the caster's own position on T-1 and put in the target position along with the target on tick T.
- The stock Ghost's Lockdown fires on the same tick as the cast animation's `wait 1`, so it finishes before the trigger can step in. Instead, give the Lockdown order to a caster whose wait is 2 frames or more (a Science Vessel) and have it fire.

```eps
// Tick T: on entering the cast state (2), insert the target and restore the DATs
if (bread(caster + 0x4D) != orderId || bread(caster + 0x4E) != 2) return 0;
const wepId = bread(ORD_WEAPON_ID + orderId);
bwrite(ORD_USE_WEP_TGT + orderId, savedToken & 1);             // restore Use Weapon Targeting
wwrite(WEP_TGT_FLAGS + wepId * 2, (savedToken / 256) & 0xFFFF); // restore Target Flags
wwrite(caster + 0x58, wread(targetU + 0x28));
wwrite(caster + 0x5A, wread(targetU + 0x2A));
dwwrite(caster + 0x5C, targetU);                                // now insert the target unit
```

### ④ Turrets, Lurkers and Missile Turrets — give attacks directly to subunits and burrowed units
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
- `GiveUnits` hands the turret ([Sub Unit](reference.md#cunit-70)) to P9 along with the body. Give the turret [Attack Unit (Normal)](reference.md#dat-orders-10) and a target directly. If the turret is already in this order's rotation state (Main Order State `3`), do not overwrite the state, so it finishes turning and then fires regardless of its starting angle.
- Move the body with [Ignore (Normal)](reference.md#dat-orders-6), and the turret turns and fires on its own while the body drives. Siege Tank shelling and Goliath anti-air work the same way.
- Giving Attack Unit (Normal) directly to a burrowed Lurker ([Status Flags](reference.md#cunit-dc) `0x10`) makes it fire spines at a target within 192 pixels while staying burrowed and cloaked. Burrow it with the [Burrow](reference.md#dat-orders-116) order.
- Widening weapon 29's [Weapons.dat - Attack Angle](reference.md#eud-656990) to `128` makes the Missile Turret fire anti-air right away without turning. Restore the stock value `16` when done.

### ⑤ Standalone Scarab — pull it out of the hidden list and hand it over
→ Concept card: [Temporary unit type swap](concepts/type-swap.md) · [Unit linked lists and free pool](concepts/unit-lists.md)
- Turning on `2` in the Scarab's (`85`) [Units.dat - Staredit Availability Flags](reference.md#eud-661518), running `CreateUnit` for P3 and restoring it in the same tick does create one. But the completion step skips the show step for hangar units (Interceptor `73`, Scarab `85`), so it stays in the hidden list under [Hidden Unit List Head](reference.md#eud-628428), and `GiveUnits` refuses `85` too.
- Giving it [Idle (Power-Up)](reference.md#dat-orders-97), which runs in the hidden-list pass, for one tick shows it, moves it to the active list and registers it for unit searches all at once.
- On the next tick, set [Unit Type](reference.md#cunit-64) to `0`, hand it to P9 with `GiveUnits`, and restore `85`. Turn on the completed bit (`0x01`), clear `0x400`, and give [Move&Attack (Scarab)](reference.md#dat-orders-65) a target: with no parent Reaver it still does not crash, and chases its target in the black fog and explodes.

```eps
// Next tick: briefly swap the type to 0, hand over to P9, launch
wwrite(sc + 0x64, 0);                    // Unit Type: so GiveUnits does not refuse 85
GiveUnits(1, 0, P3, spawnLoc, extPlayerObj);
wwrite(sc + 0x64, 85);                   // back to Scarab right away
dwwrite(sc + 0xDC, (dwread(sc + 0xDC) | 1) & 0xFFFFFBFF);
dwwrite(sc + 0x5C, targetU);
bwrite(sc + 0x4E, 0);
bwrite(sc + 0x4D, 65);                   // Move&Attack (Scarab)
```

## Caveats
- **Some things cannot work by design.** For P9–P11, Reaver and Carrier body launches, Medic healing, Defensive Matrix, Hallucination, Mind Control, Feedback, Parasite, Optical Flare and Lockdown cast by the Ghost itself do not work with this method. For Lockdown, have a Science Vessel fire it as in ③.
- **The DATs changed during the swap are shared by the whole map.** Restore Use Weapon Targeting and Target Flags right away on tick T, and restore them on the spot if the cast is interrupted. Restore the Scarab's Staredit Availability Flags within the same tick, and weapon 29's Attack Angle to `16` when done.
- **Do not give turret orders while a Siege Tank is transforming.** Skip it while the body is in the [Siege Mode](reference.md#dat-orders-98) or [Tank Mode](reference.md#dat-orders-99) order.
- **Fix self-alliance first, on frame 0.** Casting ally-target spells (Consume, Recall) before that fails, because the player's own units count as enemies.
