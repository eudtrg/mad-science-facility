# Instant Recall From Any Unit

## What the video shows
- Act 1: when a single Marine on the right casts Recall, the 7 units gathered on the left — a Siege Tank, Firebats and Marines — appear beside it. One Marine placed apart, outside the range, stays where it is. The on-screen text counts the units pulled.
- Act 2: with an enemy Overlord hovering over the ambush spot on the right, casting Recall pulls the enemy Zergling pack on the left over to the Overlord, where waiting allies cut them down. A second pack gets pulled in the same way.

## Concepts
```
 Trigger: Order Target X/Y ← point to pull from
          Main Order Timer 0 · Main Order State 1 · Order Queue Timer 0
          Main Order ID ← 137 (Use Ability (Recall))
        │
        ▼ next frame
 ① Shortcut   ── state 1 + timer 0 skips the energy check, energy cost and 22-frame wait
        │        nothing anywhere checks for an Arbiter or the research
        ▼
 ② Selection  ── units whose box touches ±64 pixels of the point and share the caster's owner
        ▼
 ③ Placement  ── into free spots within ±128 pixels of the caster · tanks bring their turret
```

### ① Shortcut — state 1 and timer 0
→ Concept card: [Current order](concepts/current-order.md)
The first thing the [Use Ability (Recall)](reference.md#dat-orders-137) handler checks is whether [Main Order State](reference.md#cunit-4e) is `1` and [Main Order Timer](reference.md#cunit-54) is `0`. If both hold, it skips the energy check, the energy cost and the 22-frame wait entirely, and goes straight to finding and moving units.
- Nothing in the handler checks for an Arbiter or Recall research, so any unit works. No global table is touched.
- The departure portal is skipped too, so only the swirl at the arrival end shows.
- With [Order Queue Timer](reference.md#cunit-85) at `0`, it goes off on the next frame without waiting for the 9-frame cycle.
- Recall is an order that plays no cast animation. Even a Marine or Overlord with no cast motion leaves no "rock" (the boulder that appears over a unit when a missing animation is called).

```eps
// caster is a living unit, (x, y) are pixel coordinates inside the map
function castInstantRecall(caster, x, y) {
    wwrite(caster + 0x58, x);   // Order Target X
    wwrite(caster + 0x5A, y);   // Order Target Y
    bwrite(caster + 0x54, 0);   // timer 0 + state 1: skips the energy check and 22-frame wait
    bwrite(caster + 0x4E, 1);
    bwrite(caster + 0x85, 0);   // nonzero means waiting for the 9-frame cycle
    bwrite(caster + 0x4D, 137); // Use Ability (Recall)
}
```

### ② Selection — a box, not a circle, keyed on owner
It picks units whose collision box touches a box of ±64 pixels horizontally and vertically around [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a). Diagonally it reaches about 90 pixels. The only selection rule is sharing the caster's owner, and it pulls units even if the caster cannot see that spot.
- Not pulled even with the same owner: buildings (including lifted Terran buildings), invincible units and units in stasis, burrowed units and planted mines, Larvae, Eggs and Lurker Eggs, hallucinations, and units inside transports or bunkers.
- Pulled: sieged tanks, Cocoons, Interceptors in flight, and transports themselves.
- So with an enemy-owned unit as the caster, enemy troops come to its side. Invincibility is only filtered on the side being pulled, so the enemy caster can be invincible. An invincible enemy Overlord hovering over an ambush spot becomes a black hole.

### ③ Placement — into free spots beside the caster
Pulled units are placed in free spots within ±128 pixels of the caster, and tanks bring their turret subunit along. A unit with no free spot stays where it was.
- Pulled units lose whatever command they had and go idle (Cocoons excepted). A Ghost aiming a nuke has it cancelled.
- The caster also moves on to its default order or its next queued command after the recall.

## Caveats
- **To pull enemies, the caster must belong to the enemy player from the start.** Create it as enemy-owned with `CreateUnit` or hand it over with `GiveUnits`. Changing [Player ID](reference.md#cunit-4c) directly can break the player unit lists.
- **Recall does not go off if the caster cannot act.** Inside a transport or bunker, under Lockdown, Stasis or Maelstrom, or disabled, it does not run. On a building under construction or upgrading, it overwrites the order in progress. Filter such units out before casting.
- **Make sure the coordinates are inside the map.** A coordinate built by subtraction that goes below zero wraps to a value like `65486` and searches the wrong place.
- **Pulled units lose their commands.** Units that were moving, attacking or aiming a nuke go idle too, so give them new orders after the pull.
