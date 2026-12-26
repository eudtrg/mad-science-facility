# A Consume Beam That Follows Its Target Anywhere

## What the video shows
- A 0-energy Defiler floating in Probe form casts Consume on an enemy Carrier across a river, and the beam connects at once. Spores also spread to the escorting Corsair next to it.
- Sending the Carrier group far away with `[J]` does not break the beam; it follows them, spores on both the Carrier and the Corsair stack to 9/9, and each hit on shields rises to 9 damage.
- `[K]` stops it and the beam cuts out at once; `[L]` resets the arena. A stock Probe mining minerals nearby is shown for comparison.

## Concepts
```
 ① Defiler flingy = Probe ── its look and iscript become the Probe's
        │
 ② Consume order → weapon targeting ── Consume weapon: air only, initial range 288
        │ once in range
        ▼
 ③ Cast animation = 15 ── fires a particle beam every 9–11 frames, never sends the end signal
        │ the order never ends and keeps taking the target position → follows at any distance
        ▼
 ④ Particle beam Effect = 18 (Corrosive Acid) ── base damage 0, yet deals spore-count damage, 0–9 spores
```

### ① Probe flingy — a body that has animation 15
→ Concept card: [Flingy](concepts/flingy.md)

Set the [Zerg Defiler](reference.md#dat-units-46)'s [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) to `42` ([Probe](reference.md#dat-flingy-42)). The sprite, image and iscript follow that flingy and become the Probe's (iscript 156), and the Defiler hovers and glides like a Probe.
- Animation 15 in the Probe's iscript holds the loop that fires the mining particle beam. The stock Defiler (flingy 4, iscript 9) has an empty animation 15 and would freeze.
- The flingy is fixed when a unit is created, so always change it before creating the Defiler.

### ② Switching to weapon targeting — letting it target enemy air ships
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

The stock [Use Ability (Consume)](reference.md#dat-orders-145) uses its own target check that rejects enemy units and non-Zerg units. It costs 0 energy, so a 0-energy Defiler can use it.
- Turning on entry 145 of [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) (`1`) sends both the click cursor and the order handler to the [Consume](reference.md#dat-weapons-61) weapon's target check.
- Changing that weapon's [Weapons.dat - Target Flags](reference.md#eud-657998) from stock `283` (own units only, organic) to `1` (air only) allows mechanical air units such as Carriers and Battlecruisers.
- Raise [Weapons.dat - Maximum Range](reference.md#eud-657470) from stock `16` to `288` (9 tiles). At 16 the Defiler cannot get under air units over rivers or cliffs, pathfinding fails and the cast is cancelled.

### ③ A channel that never ends — no end signal, so range is never asked again
→ Concept card: [Images and iscript](concepts/iscript.md)

Once in range, Consume plays the animation stored in entry 145 of [Orders.dat - Animation](reference.md#eud-664d40) and sets [Main Order State](reference.md#cunit-4e) to `2`. Set that value to `15`.
- Animation 15 in the Probe's iscript fires [Particle Beam (Harvest)](reference.md#dat-weapons-63) every 9–11 frames and never sends the signal that ends the order (`sigorder 2`).
- So the order handler never asks about the range limit again. Each time the Consume order is processed (every 9 frames by default) it just takes the target's position and follows it to the edge of the map.
- Consume is an interruptible order, so [Stop](reference.md#dat-orders-1) or a move command cuts it off at once.
- Leaving the stock value `7` (Cast Spell) freezes the unit, because that animation is empty in the Probe's iscript, and the beam loop never starts.

### ④ Corrosive acid beam — a 0-damage weapon grows 18-fold
The particle beam appears right on the target ([Weapons.dat - Behavior](reference.md#eud-656670) `2`) and its stock [Weapons.dat - Damage Amount](reference.md#eud-656eb0) is `0`. Change only [Weapons.dat - Effect](reference.md#eud-6566f8) to `18` (Corrosive Acid).
- Damage calculation adds the target's [Acid Spore Count](reference.md#cunit-126) × 1 directly. With 0 spores the minimum 0.5 applies.
- The spore step then adds one spore to every enemy and allied air unit (all but the firing player's own) within ±64 pixels horizontally and vertically of the hit target, up to 9.
- So against shields each hit grows from 0.5 to 9 (18-fold), and nearby escorts stack up too. Once shields are gone, armor is subtracted from HP damage, so a 4-armor Carrier takes 5 HP damage at 9 spores.

### All six fields at once
None of the six can be skipped. Without the flingy there is no animation 15 and the unit freezes; without weapon targeting enemy casts are rejected; without the target flags mechanical air units are rejected; without the range the cast is cancelled; without the cast animation the unit freezes; without the Effect only the beam shows, with 0 damage and 0 spores.

```eps
function initPrismaticBeam(lockRange) {
    bwrite(0x6644F8 + 46, 42);          // Defiler flingy = Probe
    bwrite(0x664B00 + 145, 1);          // Consume: use weapon targeting
    wwrite(0x657998 + 61 * 2, 1);       // Consume weapon targets: air only
    dwwrite(0x657470 + 61 * 4, lockRange); // Consume weapon initial range (288)
    bwrite(0x664D40 + 145, 15);         // Consume cast animation = 15
    bwrite(0x6566F8 + 63, 18);          // particle beam Effect = Corrosive Acid
}
```

## Caveats
- **Disable Burrow, Dark Swarm and Plague for the Defiler's owner.** The Probe's iscript has an empty Cast Spell (animation 7) and no burrow animations (24–26). Block techs 11, 14 and 15 for that player in the map's tech settings so only Consume remains on the command card.
- **Do not use Defilers that existed before the flingy change.** Stock Defilers pre-placed on the map have an empty animation 15 and freeze. Always create Defilers after changing the flingy.
- **The changed tables are shared by the whole map and every player.** Every Defiler's look and Consume change, and the stock Consume that absorbs friendly Zerg can no longer be used.
- **The stock Probe's mining beam becomes corrosive acid too.** Minerals are invincible ground targets, so no damage or spores build up on them, but spores do spread when another player's air units, enemy or allied, are within ±64 pixels horizontally and vertically of the mineral being mined.
- The Probe body, the particle beam and the spore overlay all use their stock pairs, so no rock appears from calling a missing animation.
