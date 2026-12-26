# Instant Infested Terran Blasts and Remote Scarab Strikes

## What the video shows
- Act 1: two standing Infested Terrans. The left one gets order 171 (Attack (Trap)) but has no target, so it fizzles with no damage; the right one, with this technique, sets off a 500 splash explosion on the spot.
- `[K]` Act 2: a walking Infested Terran explodes by itself the moment it reaches its destination.
- `[L]` Act 3: two standing Scarabs drop 100 and 125 damage explosions on a spot across the map, past a wall and Disruption Webs on both sides. The P1 Zealot next to the Scarabs is not hurt.

## Concepts
```
 ① Straight into state 1 ── write order 135 with state 1 and order timer 0
        │
        ▼
 ② Only the arrival check ── state 1 calls only the arrival check, with no move command
        │                    standing still: true at once → writes itself as target, plays animation 13
        │                    walking: false → true within 8 frames after arrival
        ▼
 ③ Freeing a Scarab       ── move a Scarab from the hidden list to the visible list and plant it in place
        │
        ▼
 ④ Remote bullet          ── the Scarab's animation 13 creates a Scarab bullet at the order target position
```

### ① Straight into state 1 — one short call
→ Concept card: [Current order](concepts/current-order.md)
Write `1` to [Main Order State](reference.md#cunit-4e), `0` to [Order Queue Timer](reference.md#cunit-85) and `135` ([Attack Ground (Infested Terran)](reference.md#dat-orders-135)) to [Main Order ID](reference.md#cunit-4d). With the order timer at 0, it runs on the next frame instead of waiting for the 9-frame cycle.
- Allowed units are the Infested Terran ([Infested Terran](reference.md#dat-units-50)) and the Scarab ([Protoss Scarab](reference.md#dat-units-85)).
- The Vulture (`2`) and Raynor's Vulture (`19`) are rejected explicitly, because their animation 13 runs `end` and deletes the unit's image.

```eps
function triggerOrder135State1(u) {
    if (canUseOrder135State1(u) == 0) return 0;         // Infested Terran or Scarab only
    if (isUnitHidden(u) != 0) return 0;                 // not from the hidden list
    if ((dwread(u + 0xDC) & 0x80000) != 0) return 0;    // not with the move-failed bit on
    bwrite(u + 0x4E, 1);    // state 1
    bwrite(u + 0x85, 0);    // order timer 0
    bwrite(u + 0x4D, 135);  // Attack Ground (Infested Terran)
    return 1;
}
```

### ② Only the arrival check — at once when standing, on arrival when walking
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
Order 135 issues a move to the destination only in state 0; state 1 just calls the arrival check.
- **Standing still**: if [Target Pos X](reference.md#cunit-10) and [Target Pos Y](reference.md#cunit-12) equal the current position and `0x80000` (move failed) in [Status Flags](reference.md#cunit-dc) is off, the arrival check is true at once. It skips the distance check that only runs after a failed move, writes the unit itself into [Order Target Unit](reference.md#cunit-5c) and runs animation 13 in the same pass. The Infested Terran finishes the [Suicide (Infested Terran)](reference.md#dat-weapons-54) 500 splash explosion, the fire effect and its own removal in one go. No global table is changed.
- **Comparison**: order 171 ([Attack (Trap)](reference.md#dat-orders-171)) calls animation 13 without filling Order Target Unit. On an Infested Terran with no target, `attackwith 1` returns at once with 0 damage, and the unit does not disappear.
- **Walking**: start a move with order 6 ([Ignore (Normal)](reference.md#dat-orders-6)), then switch to state 1. The move command is not overwritten, so the unit walks its path to the end. The arrival check stays false while walking and turns true within 8 frames after arrival, so it explodes by itself with no trigger loop measuring distance. To match the arrival frame, write `0` to the order timer every frame while walking.

### ③ Freeing a Scarab — from the hidden list to the visible list
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)
A Scarab made with `CreateUnit` goes into the hidden list that starts at [Hidden Unit List Head](reference.md#eud-628428). Order processing for hidden units has no branch for order 135.
- To create it for 0 minerals, turn on `0x2` in the Scarab's [Units.dat - Staredit Availability Flags](reference.md#eud-661518) right before `CreateUnit` and restore it in the same frame.
- Give the new Scarab order 29 ([Infest (Queen)](reference.md#dat-orders-29)) at state 3 with [Remaining Build Time](reference.md#cunit-ac) at `0`. In one frame it moves to the visible list and the move-failed bit is cleared.
- Only the return order assigned right after, order 65 ([Move&Attack (Scarab)](reference.md#dat-orders-65)), needs to be switched to order 23 ([Nothing 2 (Normal)](reference.md#dat-orders-23)) on the next frame. Set [Target Pos X](reference.md#cunit-10), [Next Movement Waypoint X](reference.md#cunit-18), [Next Target Waypoint X](reference.md#cunit-1c), and [Order Target X](reference.md#cunit-58) / [Order Target Y](reference.md#cunit-5a) to the current position, and you have a standing, visible Scarab.

```eps
// 0-mineral creation → schedule promotion with order 29 state 3
var origAvail = wread(0x661518 + 85 * 2);
wwrite(0x661518 + 85 * 2, origAvail | 2);  // turn on briefly
var sc = dwread(0x628438);                 // next unit slot to be used
CreateUnit(1, 85, spawnLoc, owner);
wwrite(0x661518 + 85 * 2, origAvail);      // restore in the same frame
bwrite(sc + 0x4E, 3);
wwrite(sc + 0xAC, 0);
bwrite(sc + 0x4D, 29);                     // Infest (Queen)
```

### ④ Remote bullet — a Scarab blast across the map
Write the remote position into the standing Scarab's Order Target X and Y, then apply state 1, order timer 0 and order 135 as in ①.
- Animation 13 of the Scarab's iscript (`160`) runs `useweapon 82` and creates a [Scarab](reference.md#dat-weapons-82) bullet right at that position. Walls and fog do not matter, and `82` is on the Disruption Web allow-list at bullet creation, so it fires through webs too.
- The Scarab body disappears on the frame after firing, and its unit slot is freed 10 frames after firing. Damage lands 5 frames after firing. Damage is 100, or 125 with level 1 [Scarab Damage](reference.md#dat-upgrades-35).
- The circular impact marker is hidden in the stock game. To show it, set sprite `370`'s [Sprites.dat - Visible](reference.md#eud-665c48) to `1`.

## Caveats
- **The instant blast and arrival blast change no global tables. Only the remote strike uses two fields.** The 0-mineral Scarab turns `0x2` in Staredit Availability Flags on and off within one frame. Sprites.dat - Visible, which shows the impact marker, applies to all players and to all 19 weapons sharing bullet flingy `172`, so restore the stock `0` when you do not need it.
- **Only Infested Terrans and Scarabs are allowed.** The Vulture and Raynor's Vulture run `end` in animation 13 and delete their image. Do not use this call on other types.
- **Friend-or-foe rules differ.** The Infested Terran blast (500) hits friend and foe alike. The Scarab blast (100–125) spares only non-target units of the same player; allied players' units take normal damage.
- **Prepare the Scarab before a remote shot.** It must already be on the visible list, standing still with `0x80000` off in Status Flags, and Order Queue Timer must be written to `0`.
