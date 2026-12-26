# A Disruption Web Only Chosen Units Can Fire Through

## What the video shows
A Marine on the left, Stukov in the middle and a Ghost on the right each fire at a target. The on-screen text is the damage each has dealt.

- With the web on and wide, the Marine and Stukov cannot fire; only the Ghost keeps shooting.
- With the web off (`[J]`), all three start firing at once.
- With the web shrunk to the middle (`[K]`), the Marine outside it fires again.

## Concepts
```
 ① Map-wide switch    ── one value turns the map's Disruption Web effect on and off
 ② Coverage size      ── enlarging one web's collision box widens the area it covers
        │
        ▼ attacking inside the web
 ③ Blocked and unblocked orders ── normal attack orders check the web and stop; auto-acquire, attack-move, patrol and right-click do not
        │
        ▼ when the unblocked path calls a spell order
 ④ Firing through a spell order ── at bullet creation, only weapons on the allow-list fire inside the web
```

### ① Map-wide switch — turns every web effect on or off at once
Each frame, Disruption Web processing first clears every ground unit's web mark, then skips the coverage pass entirely if the completed count of neutral (P12) Disruption Webs is 0.
- That count is the fixed Disruption Web (`105`) / P12 cell (`0x5861C0`) inside the global [Completed Unit Counts Table](reference.md#game-5cf4). Write `1` to turn it on and `0` to turn it off. It switches within one frame without moving units or changing ownership.
- When removing a web would push the count below zero, the engine clamps it to 0.

```eps
// Fixed Disruption Web (105) / P12 cell in the global Completed Unit Counts table
function setBarrierGate(on) {
    if (on != 0) dwwrite(0x5861C0, 1); // web effect on, map-wide
    else dwwrite(0x5861C0, 0);         // skips the whole coverage pass
}
```

### ② Coverage size — one web covers a wide area
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)
The coverage pass reads the Disruption Web's [Units.dat - Unit Dimensions](reference.md#eud-6617c8) box every frame and applies no unit size cap. Enlarging one web's box covers a wide area beyond its sprite right away.
- So triggers can create webs, set the Disruption Web (`105`) [Units.dat - Staredit Availability Flags](reference.md#eud-661518) to `0x1CF`.
- Setting a created web's [Remove Timer](reference.md#cunit-110) to `0` keeps it forever. Hand it to the neutral player with `GiveUnits`.

### ③ Blocked and unblocked orders — where the paths split
- Normal attack orders ([Attack Unit (Normal)](reference.md#dat-orders-10), [Attack In Range](reference.md#dat-orders-11), [Attack (Building)](reference.md#dat-orders-19), [Hold Position (Normal)](reference.md#dat-orders-107)) check the attacker's web mark before even looking at the weapon, and stop firing.
- Idle auto-acquire ([Guard (Player)](reference.md#dat-orders-3)), attack-move ([Attack Move](reference.md#dat-orders-14)), patrol ([Patrol (Normal)](reference.md#dat-orders-152)) and right-click do not check the web mark and simply run the unit's [Units.dat - Attack Unit Order](reference.md#eud-663320).

### ④ Firing through a spell order — only allow-listed weapons pierce the web
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)
With a spell order in the attack order slot, the unit goes through its cast animation to create a bullet. Bullet creation has an allow-list of 23 weapons that still fire inside a web, and it includes the unused weapons `50`, `51` and `68`.
- Make the spell order [Use Ability (Spawn Broodling)](reference.md#dat-orders-121) act like normal fire: [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) `1`, [Orders.dat - Targeting](reference.md#eud-665880) `50`, [Orders.dat - Energy Technology](reference.md#eud-664e00) `44` (no tech, so no energy or research needed).
- Set the shooter's (Ghost) [Units.dat - Attack Unit Order](reference.md#eud-663320) to `121` and [Units.dat - Ground Weapon](reference.md#eud-6636b8) to `50`. After each cast it returns to idle and acquires again, so it keeps firing.

```eps
// Global Orders.dat table: spell order 121 becomes energy-free normal fire
bwrite(0x664B00 + 121, 1);  // Use Weapon Targeting: weapon target check
bwrite(0x665880 + 121, 50); // Targeting: weapon 50, on the allow-list
bwrite(0x664E00 + 121, 44); // Energy Technology: no tech
// Global Units.dat table: the Ghost (1) fires with that order
bwrite(0x663320 + 1, 121);  // Attack Unit Order
bwrite(0x6636B8 + 1, 50);   // Ground Weapon
```
- Stukov, for comparison, has [Use Ability (Restoration)](reference.md#dat-orders-180) with weapon `30`, which is not on the list. With the same setup, no bullet is created inside the web, so it stops.
- For right-click attacks, set both orders' [Orders.dat - Dat Requirement Offset](reference.md#eud-665580) to `173`, the same as the normal attack. The engine overwrites it with 0 on first use, so set it again every frame.

## Caveats
- **The data used is shared by the whole map.** Orders 121 (Broodling) and 180 (Restoration), weapon 30 (Yamato) and the Disruption Web collision box change for stock spells, weapons and every Disruption Web too. If stock spells are needed, substitute another spell order your map does not use (such as `142`, `145`, `185` or `186`).
- **The enlarged box can trip spawn placement checks.** When creating another web, or when creating ground units in that area after moving a widened web with `MoveUnit` or similar, briefly restore the stock size `[60, 40, 59, 39]` and widen it again in the same tick.
- **Use only ground casters with a stock cast animation as shooters:** Ghost, Stukov, Duran, Kerrigan, High Templar, Tassadar, Defiler, Dark Archon, Medic. Other units call a missing animation and leave a rock.
- **Single-target weapons need [Weapons.dat - Behavior](reference.md#eud-656670) `1` (homing).** With `0`, damage lands, but the bullet graphic explodes at the initial position and looks like a miss.
- **Keep the web's coordinate plus each box side at 32,767 or less.** Beyond that the signed 16-bit value flips.
