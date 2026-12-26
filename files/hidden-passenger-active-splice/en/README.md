# Passengers That Fight From Inside Transports

## What the video shows
- `[J]`: two Shuttles fly out, one carrying a Dragoon and an Archon, the other a Goliath, a High Templar and a Reaver. The passengers fire out from inside and drop a Psionic Storm, wiping out every enemy without a single passenger getting hit.
- `[K]`: the SCV inside a Bunker restores the Bunker's lost HP, and the Medic inside heals wounded Marines standing against the Bunker. The Medic is never dragged out of the Bunker.
- `[L]`: passengers are forced out and loaded back in. A Shuttle that is shot down takes its passenger with it, and the SCV walks out of a destroyed Bunker.

## Concepts
```
 Active list  [sentinel head] ⇄ [passenger] ⇄ [transport…] ⇄ … ⇄ [sentinel tail]
                                   ▲
                                   │ ① six links fixed to move it
 Hidden list  [sentinel head] ⇄ … ⇄ [passenger] ⇄ … ⇄ [sentinel tail]

 ① Moving an inner node ── heads and tails are left to sentinels; only the passenger moves behind the active head
 ② Orders while hidden  ── hidden flag and sprite stay; orders run and it cannot be targeted
 ③ Following the transport ── movement state 7 · 256 pixels per frame · movable bit off
 ④ Per-passenger orders ── hold fire · Storm · Reaver Scarabs · Bunker repair · healing outside the Bunker
```

### ① Moving an inner node — never touching the heads
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

The active list ([First Unit Pointer](reference.md#eud-628430)) and the hidden list ([Hidden Unit List Head](reference.md#eud-628428)) always insert new nodes right after the head. This rule is used to pin both lists' heads and tails to sentinel units.
- The first unit created in the map stays the active head for good, and the second becomes the tail. The first unit loaded into a Bunker becomes the hidden head, and the next one loaded becomes the tail. These four are made invincible and kept off-screen.
- Never write the head fields directly; they can fall out of step with list information the engine keeps separately. Only move passenger nodes, which always have neighbors on both sides.
- Moving one fixes six [Previous Unit](reference.md#cunit-00)/[Next Unit](reference.md#cunit-04) links: two on the hidden-list neighbors, two on the passenger, two on the active-list neighbors.
- The readiness check before moving only verifies that both heads are still those original sentinels and that a node follows each head. If either is off, nothing is moved.

```eps
function spliceHiddenAfterNode(u, node) {
    const aNext = dwread(node + 0x04);   // the active head's old next
    const hPrev = dwread(u + 0x00);      // previous neighbor in the hidden list
    const hNext = dwread(u + 0x04);      // next neighbor in the hidden list
    if (aNext == 0 || hPrev == 0 || hNext == 0) return 0;
    dwwrite(hPrev + 0x04, hNext);        // join the hidden-list neighbors
    dwwrite(hNext + 0x00, hPrev);
    dwwrite(u + 0x00, node);             // passenger right after the head
    dwwrite(u + 0x04, aNext);
    dwwrite(node + 0x04, u);
    dwwrite(aNext + 0x00, u);
    return 1;
}
```

Create the transports, Bunkers and enemies first, load the passengers, then move them. Each passenger then sits right after the head and is processed before its own transport.
- Unload and destruction handling detach the passenger node through its own previous and next links, then reinsert it after the active head. With the passenger already inside the active list, that detach lines up cleanly.
- If a passenger sits right after its transport, the list walk runs over the head segment a second time in the same frame after reinsertion. Placing it right after the head avoids that double processing.

### ② Orders while hidden — doing its job without being a target
The hidden list holding units loaded in transports or Bunkers also runs separately every frame, but aside from movement and cooldowns it only handles a few orders such as dying and Bunker firing, so attacks, spells, repair and healing do not run.
- Put a passenger node back in the active list and its orders run while its hidden flag and hidden sprite stay as they are.
- Hidden units are not in the spatial search table, so enemy target searches never find them.
- On unload, or when the transport is shot down, the engine unloads the passenger or handles it along with the transport as usual.

### ③ Following the transport — snapping to the Shuttle within one frame
→ Concept card: [Flingy](concepts/flingy.md)

Each frame, Shuttle passengers get these values.
- Put the Shuttle's position in [Target Pos X](reference.md#cunit-10)/[Y](reference.md#cunit-12) and [Next Movement Waypoint X](reference.md#cunit-18)/[Y](reference.md#cunit-1a) so they head straight there with no pathfinding.
- [Movement State](reference.md#cunit-97) `7` (straight line, ignoring collision), [Flingy Movement Type](reference.md#cunit-27) `1` (stop on arrival), [Flingy Top Speed](reference.md#cunit-34), [Current Speed 1](reference.md#cunit-38) and [Move Speed](reference.md#cunit-3c) `0x10000` (256 pixels per frame), and [Flingy Acceleration](reference.md#cunit-48) `0x7FFF` (top speed without acceleration). The passenger snaps to the Shuttle within one frame, and a [Sub Unit](reference.md#cunit-70) such as the Goliath's turret follows its body.
- Clear the movable bit with [Status Flags](reference.md#cunit-dc) `& 0xFFFDFFFF` so the unit drops out of unit pushing and is not shoved away while overlapping the Shuttle. Rewriting the movement target to the Shuttle's coordinates every frame keeps the position on the Shuttle.
- On unload, read [Flingy.dat - Top Speed](reference.md#eud-6c9ef8), [Flingy.dat - Acceleration](reference.md#eud-6c9c78) and [Flingy.dat - Movement Control](reference.md#eud-6c9858) for the flingy the type's [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) points at, and restore the movement fields.

### ④ Per-passenger orders — firing, casting, repairing, healing
→ Concept card: [Current order](concepts/current-order.md)
- **Dragoon, Goliath, Archon**: give [Hold Position (Normal)](reference.md#dat-orders-107) every frame so they fire in place at enemies in range.
- **High Templar**: after the Shuttle stops, give [Use Ability (Psionic Storm)](reference.md#dat-orders-142). The Storm order delays the cast while the caster is moving, is not facing the right way, or is still on spell cooldown, so with the movement target set to its own spot, it casts on the first frame.
- **Reaver**: before boarding, put a Scarab (`85`) in [Build Queue 1](reference.md#cunit-98) and set [Secondary Order ID](reference.md#cunit-a6) to [Training (Subunit)](reference.md#dat-orders-63) to build three real Scarabs. The demo cuts [Remaining Build Time](reference.md#cunit-ac) to `1` to fill them at once. After boarding, [Hold Position (Reaver)](reference.md#dat-orders-62) fires at enemies in range.
- **Bunker SCV**: a Terran unit needing one slot, it boards a stock Bunker as is. Set [Order Target Unit](reference.md#cunit-5c) to its own Bunker and give [Repair Unit (SCV)](reference.md#dat-orders-34).
- **Bunker Medic**: pin [Movement State](reference.md#cunit-97) at `6` (movement frozen), and give [Use Ability (Heal)](reference.md#dat-orders-176) only while the patient is within 30 pixels outside the Bunker.

## Caveats
- **Never write either list's head field.** Keep the four sentinels invincible and off-screen. If a head unit changes or no node follows a head, the readiness check fails and nothing is moved.
- **Do not turn on the in-building bit `0x20` for Dropship, Shuttle or Overlord passengers, and do not write `0` to [Flingy Turn Radius](reference.md#cunit-22).** With `0x20` on, the game crashes the moment the passenger fires, and turn radius `0` crashes the game on a frame where facing is off near the target.
- **Use movement freeze together with the heal order for Bunker Medics.** Left at movement state `7`, a Medic given [Move (Medic)](reference.md#dat-orders-177) drags its hidden position out of the Bunker.
- **Full-HP checks assume 350 for the Bunker and 40 for Marines.** For maps with changed HP or patients other than Marines, change these values.
- **Restore the movement fields right before unloading or in the frame of unloading.** Otherwise the unloaded unit stays at 256 pixels per frame and unable to move.
- **Location-based triggers can see moved passengers at the transport's position.** Filter triggers such as `Bring` and `KillUnitAt` by unit type.
- **No global tables are written.** Units.dat and Flingy.dat are only read for the restore values, and Psionic Storm is enabled through the player's research state. It stayed in sync in two-window multiplayer as well.
- **A Shuttle holds 8 slots.** Dragoons, Archons and Reavers take 4 and Goliaths and High Templar take 2, so the demo puts a Dragoon and an Archon in Shuttle A, and a Goliath, a High Templar and a Reaver in Shuttle B.
