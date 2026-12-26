# A Boss Weak Point Floating Away from Its Body

## What the video shows
- `[J]`: An Archon boss walks 200 pixels, and the weak point offset to its lower right follows along. Siege Tank shells and Psionic Storm land on its body and its shields do not drop. Mutalisk glaives bounce on the empty ground at the weak point, and EMP and Plague cast there drop the boss's shields to 0 and plague it.
- `[K]`: With game time past 600 seconds, the weak point teleports to the boss's lower left. No flag appears, and an EMP fired at the new spot hits the boss.
- Also in `[K]`, an allied Marine and an enemy Marine walk toward a vertical line of three Supply Depots. The allied Marine is blocked; the enemy Marine walks straight through the buildings.

## Concepts
```
 ① Signed box           ── mixing negative values into the four box sides moves the whole box out to (dx, dy)
        │
        ▼ when it walks
 ② Box that travels     ── movement only adds the delta to the registered box
        │                   even after restoring stock values it follows at the same offset
        ▼ when attacks, spells and locations look for units
 ③ Body immune, void hit ── they read the registered box, not the position
        │
        ▼ mid-fight
 ④ Moving the weak point ── a flag order re-registers the box; cleanup on the next frame

 Bonus: one-way wall    ── one building status bit blocks only allies
```

### ① Signed box — moves the box outside the body
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)

The spatial index used to find units reads all four values of [Units.dat - Unit Dimensions](reference.md#eud-6617c8) (left, top, right, bottom) as signed 16-bit numbers when a unit is inserted, and registers the rectangle `[x - L, y - T, x + R, y + B]`.
- To put a box with half-width `hw` and half-height `hh` at `(dx, dy)` away from the body, use `L = hw - dx`, `T = hh - dy`, `R = dx + hw`, `B = dy + hh`. `-L < R` always holds, so the box never flips, and the whole box moves around `(x + dx, y + dy)`.
- Write these values right before `CreateUnit` and restore the stock values in the same frame.

```eps
const hb = 0x6617C8 + uid * 8;   // Unit Dimensions: L, T, R, B (16 bits each)
const oL = wread(hb + 0); const oT = wread(hb + 2);
const oR = wread(hb + 4); const oB = wread(hb + 6);
wwrite(hb + 0, (hw - dx) & 0xFFFF);
wwrite(hb + 2, (hh - dy) & 0xFFFF);
wwrite(hb + 4, (dx + hw) & 0xFFFF);
wwrite(hb + 6, (dy + hh) & 0xFFFF);
CreateUnit(1, uid, loc, owner);
wwrite(hb + 0, oL); wwrite(hb + 2, oT);   // restore in the same frame
wwrite(hb + 4, oR); wwrite(hb + 6, oB);
```

### ② Box that travels — stays offset even after the stock values come back
When a unit moves, the spatial index does not read [Units.dat - Unit Dimensions](reference.md#eud-6617c8) again. It just adds the movement delta to the four registered corners. So even with the table restored right after creation, the offset box moves with the boss as one rigid piece. No trigger has to realign it each frame.

### ③ Body immune, void hit — hit checks read the box, not the position
EMP, Plague, Ensnare, Stasis, Maelstrom, bouncing shots such as Mutalisk glaives, and the location `Bring` condition all find targets through the spatial index's rectangles, not unit positions. Area splash and Psionic Storm re-measure distance from the unit's actual position.
- There is no box over the visible body. With the box offset by more than `255 − radius` pixels (`159 − radius` downward), shells and storms landing squarely on the body leave shields and hit points untouched.
- Only EMP, Plague, Ensnare, Stasis, Maelstrom and bouncing shots hit the offset empty-ground weak point. Splash and storms deal no damage when they land on the weak point. A 1×1 location placed there also lets `Bring` tell whether something entered the weak point.

### ④ Moving the weak point — a flag order re-registers the box
→ Concept card: [Current order](concepts/current-order.md) · [Command card](concepts/button-set.md)

Order 155 ([Unknown CTF COP 2](reference.md#dat-orders-155)) is originally a flag-placing order. It takes the unit out of the spatial index, puts it back at its current position with the current [Units.dat - Unit Dimensions](reference.md#eud-6617c8) values, and moves on to Order 153 ([CTF COP (Initialize)](reference.md#dat-orders-153)). The weak point moves without killing or recreating the unit.
- **Frame T**: write the new box values and clear that type's [Units.dat - Building Dimensions](reference.md#eud-662860) to `0` so the ground flatness check passes. Set the order target position to where the unit stands, then write `155` to [Main Order ID](reference.md#cunit-4d).
- **Frame T+1**: restore both tables and overwrite the current order with Order 2 ([Guard (Normal)](reference.md#dat-orders-2)). Left running, Order 153 creates a flag (215) once [Elapsed Time](reference.md#game-e608) passes 600 seconds. Overwritten, no flag ever appears.
- Order 155 clears the unit's [Button Set](reference.md#cunit-94) to `228` (`0xE4`, empty card). Write the unit type back at T+1 to get the command card back.

```eps
// T+1: restore tables, overwrite the flag order, restore the command card
dwwrite(0x662860 + reUid * 4, bakPlace);           // Building Dimensions
wwrite(hb + 0, bakL); wwrite(hb + 2, bakT);
wwrite(hb + 4, bakR); wwrite(hb + 6, bakB);        // Unit Dimensions
bwrite(reUnit + 0x4E, 0);
bwrite(reUnit + 0x4D, 2);                          // Guard instead of order 153
wwrite(reUnit + 0x94, reUid);                      // Button Set = unit type
```

### Bonus: one-way wall — one building status bit blocks only allies
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

With `0x400000` set in a building's [Status Flags](reference.md#cunit-dc), the ground path collision check treats that building as a wall only for allied units and skips collision for enemy units. Allies are blocked while enemies walk through the building. Clear the bit and it is a normal building again.

## Caveats
- **Both tables are shared by the whole map.** [Units.dat - Unit Dimensions](reference.md#eud-6617c8) and [Units.dat - Building Dimensions](reference.md#eud-662860) are shared by every player's units of that type. Restore them in the same frame when creating, and when moving the weak point always restore both tables and [Button Set](reference.md#cunit-94) and overwrite Order 153 on the next frame (T+1). Miss it and a flag appears and other units of the same type spawn with the altered box.
- **Move one weak point at a time, over two consecutive frames.** After starting at T, do not move another unit until the T+1 cleanup is done. There is only one set of backups.
- **To catch only the weak point with a 1×1 `Bring`, offset it far to the southeast.** Location area search picks candidates within the maximum unit width `256` and height `160` from the location's left edge, then filters again with `x - box left <= location right`. So use `dx > 0`, `dy > 0` and keep `dx - hw > 256` (e.g. `dx = +272`, `dy = +192`, `hw = 8`) for the body spot and the weak point spot to separate cleanly.
- **The `Bring` condition keeps a one-entry cache keyed by location number.** To test the same location twice in one frame after moving it with `setloc`, run one `Bring` on a different location (e.g. `Anywhere`) in between to clear the cache.
- **Do not use it on buildings, and keep box values within 16 bits.** Both functions reject building units, half-sizes of `0` or above `1024`, and `|dx| + hw >= 32000`. Going past the 16-bit range flips the box, scrambles the spatial index and can cause an infinite loop.
