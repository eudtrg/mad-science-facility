# Bullets Whose Owner Splits in Mid-Flight

## What the video shows
- `[J]`: A P2 Mutalisk fires a Glave Wurm at a P1 Dropship and is handed to P1 right after. The first hit strikes the Dropship it was aimed at; the second and third skip the closer P1 SCV and bounce to two SCVs of its former ally, P2.
- `[K]`: The P2 Queen is handed over while its Spawn Broodlings shot is in flight, and two P1 Broodlings emerge where it hits.
- `[L]`: The P2 Lurker is handed over while its spines travel. The former ally's P2 SCV is untouched as the spines pass, while two SCVs of the new ally, P1, and a third-party P3 SCV fall. After the scenes you can control the transferred units yourself.

## Concepts
```
 At bullet creation
   bullet ─┬─ player : copies the shooter's player number (P2)
           └─ source : pointer to the shooter ──▶ shooter
                                                    │ GiveUnits / Mind Control in mid-flight
                                                    ▼
                                                  shooter owner P2 → P1   (the bullet is not updated)

 ② Follows the owner of source (new owner) ── Glave Wurm's next target, Broodling owner and kill credit, unit Kill Count
 ③ Follows the bullet's player (old owner) ── enemy splash immunity, attack upgrades, normal-damage kill score and kill counts
 ④ When to transfer                        ── catch the firing frame from cooldown or energy, transfer before the first hit
```

### ① The bullet's two owners — transfers do not touch bullets in flight
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)
- When creating a bullet, the engine copies the shooter's player number into the bullet's [player](reference.md#cbullet-4c) and separately records a pointer to the shooter in [source](reference.md#cbullet-64).
- `GiveUnits` and Mind Control go through the same ownership transfer. It only updates the unit's [Player ID](reference.md#cunit-4c) and the player unit lists, and never walks the active bullet list.
- So transferring while the bullet is in flight splits it: the number on the bullet is the old owner, and the owner of the shooter read through source is the new one. Not a single weapon field is changed.

```eps
// hand P2 unit u to P1 with GiveUnits (loc is a spare working location)
function transferP2ToP1At(u, uid, loc) {
    if (isSafeTransferUnit(u) == 0) return 0;     // filter hallucinations, resources, interceptors, scarabs, power-ups
    if (bread(u + 0x4C) != 1) return 0;           // must currently be P2
    var x = wread(u + 0x28);
    var y = wread(u + 0x2A);
    if (x < 8) x = 8;
    if (y < 8) y = 8;
    setloc(loc, x - 8, y - 8, x + 8, y + 8);      // 16-pixel box around the shooter
    if (uid == UID_MUTALISK) GiveUnits(1, UID_MUTALISK, P2, loc, P1);
    else GiveUnits(1, "(any unit)", P2, loc, P1); // the original also calls Queen and Lurker by type
    if (bread(u + 0x4C) != 0) return 0;           // reread to confirm it went to P1
    return 1;
}
```

### ② What follows the new owner — bounce targets, Broodlings, unit kill count
- Each time the Glave Wurm hits, it decrements its remaining bounces and picks as its next target a unit within 96 pixels of the impact point that is an enemy of the shooter's current owner, passes the cloak detection check, and is not one of the last two targets hit. After the transfer it bounces to P1's enemies, that is, units of its former ally P2, skipping closer P1 units.
- When a [Use Ability (Spawn Broodling)](reference.md#dat-orders-121) bullet hits, it creates two Broodlings under the shooter's owner number and kills the target outright.
- For normal and splash damage, a unit's [Kill Count](reference.md#cunit-8f) goes up by 1 only if the shooter sees the victim as an enemy. Spawn Broodlings always raises it by 1.

### ③ What follows the old owner — splash immunity, upgrades, score
- Enemy splash, both the normal effect and the Lurker spine handler, exempts units belonging to the player number on the bullet unless they are the main target. So the former ally P2 is untouched as the spines pass, while the new ally P1 is hit.
- The attack upgrade level added to damage is also read from the number on the bullet.
- For normal and splash damage, the global per-player tables [Score Kill Total](reference.md#game-2e14), [Number of Units Killed](reference.md#game-2db4) and [Killed Unit Counts Table](reference.md#game-87b4) are credited to the player on the bullet when it differs from the victim's owner. Spawn Broodlings credits the shooter's current owner, so in `[K]` the Queen's kill goes to the new owner P1 and does not count if the victim belongs to P1.
- So in `[L]`, killing P1 SCVs goes to P2's score and the transferred Lurker's kill count stays the same (P1 does not see P1 as an enemy). Killing one P3 SCV gives P2 +100 kill score and the P1 Lurker +1 kill count together, while P1's kill score does not rise.

### ④ When and how to transfer — before the first hit
→ Concept card: [Current order](concepts/current-order.md) · [Unit status and advanced flags](concepts/unit-flags.md)
- Catch the firing frame without reading the bullet: the frame [Ground Weapon Cooldown](reference.md#cunit-55) or [Air Weapon Cooldown](reference.md#cunit-56) rises, or for casters the frame [Energy](reference.md#cunit-a2) drops.
- A Mutalisk creates its bullet 1 frame after its attack animation starts (cooldown rises to 30), launches 2 frames after, and reaches a Dropship 136 pixels away about 11 frames later. A Queen creates its bullet 3 frames after spending energy and flies 256 pixels in about 15 frames. Lurker spines start 2 frames after cooldown rises to 37 and travel 212 pixels at about 18.75 pixels per frame. So transferring 3 frames after firing for the Mutalisk and Lurker, and 6 frames after the energy drop for the Queen, catches the bullet in flight.
- For a Dark Archon transfer, write five order fields: the shooter's position to [Order Target X](reference.md#cunit-58), the shooter to [Order Target Unit](reference.md#cunit-5c), `0` to [Main Order State](reference.md#cunit-4e) and [Order Queue Timer](reference.md#cunit-85), then [Use Ability (Mind Control)](reference.md#dat-orders-182) to [Main Order ID](reference.md#cunit-4d). It needs at least 150 energy (`38400`), and ownership changes on the frame the cast finishes.
- Filter out units the transfer refuses beforehand: hallucinations with `0x40000000` in [Status Flags](reference.md#cunit-dc), minerals and geysers (`176`, `177`, `178`, `188`), Interceptors (`73`), Scarabs (`85`) and power-ups with bit `2` in [Units.dat - Advanced Flags](reference.md#eud-664080).

```eps
function castMindControl(caster, target) {
    if (wread(caster + 0x64) != UID_DARK_ARCHON) return 0;
    if (wread(caster + 0xA2) < 38400) return 0;            // 150 energy
    if (isSafeTransferUnit(target) == 0) return 0;
    if (bread(caster + 0x4C) == bread(target + 0x4C)) return 0;
    dwwrite(caster + 0x58, dwread(target + 0x28));          // Order Target X/Y
    dwwrite(caster + 0x5C, target);                         // Order Target Unit
    bwrite(caster + 0x4E, 0);                               // Main Order State
    bwrite(caster + 0x85, 0);                               // Order Queue Timer
    bwrite(caster + 0x4D, 182);                             // Use Ability (Mind Control)
    return 1;
}
```

### If the shooter disappears mid-flight
When a unit is removed, the engine walks the active bullet list and clears any source pointing to it to 0. The first hit still lands normally with the old owner's upgrades from the bullet, and bounces, which depend on the shooter, stop right there.

## Caveats
- **Never write [Player ID](reference.md#cunit-4c) directly.** The player unit lists stay on the old owner's side, and when that unit disappears the lists break and the game crashes. Always transfer with `GiveUnits` or Mind Control.
- **Transfer before the first hit.** Bounce targets, Broodlings and splash immunity use the two owners at the moment of damage, so transferring after the hit behaves like stock. Mind Control transfers on the frame the cast is processed, later than `GiveUnits`, and if the Dark Archon is out of range the first hit may land while it approaches.
- **Do not stack units of the same type around the shooter.** `GiveUnits` hands over one P2 unit of that type inside the 16-pixel box, so a different unit may be transferred. The function rereads the shooter's owner and returns `0`, but it does not give back the other unit.
- **Stop the transferred shooter's next attack.** The transferred shooter keeps its original attack order and may fire again at the target, now an ally. On the frame the transfer is confirmed, the video raises the Mutalisk's cooldown to 160 and stops it, and raises only the Lurker's cooldown to 120 so one line of spines plays out. The Queen is left as is.
- **Pick the transfer moment from synced fields only.** Transfers are standard trigger actions and orders, so every player gets the same result on the same frame, and no global table is changed. Time it only from synced fields like cooldown and energy. The demo map marks Spawn Broodlings for P1 and P2 and Mind Control for P1 as researched, sets P1, P2 and P3 as mutual enemies, and its scene keys only work in single player.
