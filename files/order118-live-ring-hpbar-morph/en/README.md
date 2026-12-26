# Selection Circles and HP Bars That Change Size

## What the video shows
The Marine, Ultralisk and Battlecruiser on the left get resized; the same three on the right are stock. All six are drag-selected together.

- `[J]`: the left Marine and Battlecruiser get a Xel'Naga Temple-sized circle and a 148-pixel HP bar, and the Ultralisk a Command Center-sized circle and a 109-pixel HP bar. Their look and type stay the same, and it holds after deselecting and selecting again. The 150/110 in the on-screen text are the configured values in the table.
- `[K]`: all three shrink to Zergling/Interceptor size (19 pixels), leaving a tiny ring and bar under the huge Ultralisk and Battlecruiser.
- `[L]`: they return to stock sizes (19, 52 and 73 pixels).

## Concepts
```
 ① Blocked paths           ── the circle/bar size tables are read-only, and writing the sprite ID directly rebuilds nothing
        │
        ▼ instead
 ② One-tick flingy swap    ── briefly point the unit's flingy sprite ID at the target sprite
        │
        ▼ same tick
 ③ Straight to Unburrow 2  ── skip animation, elevation and collision; rebuild only the circle and bars from the new sprite
        │
        ▼ next frame
 ④ Restore and correct     ── restore the flingy, and fix it up again if the 150-frame timer reshuffle hits
```

### ① Blocked paths — neither the tables nor the ID work directly
- The three fields that set circle and bar sizes, [Sprites.dat - HP Bar Length](reference.md#eud-665e50), [Sprites.dat - Selection Circle](reference.md#eud-665ac0) and [Sprites.dat - Selection Vertical Offset](reference.md#eud-665fd8), are all read-only; writes are ignored.
- Writing [Sprite ID](reference.md#csprite-08) directly ignores IDs `228` and up (Marine `235`, Command Center `252`, Xel'Naga Temple `497` and 112 Terran, building and Brood War sprites in all) and does not rebuild the circle or bar images.
- HD uses the smaller of the current table width and the width recorded at creation, so a small unit's HP bar never gets wider this way.

### ② One-tick flingy swap — changes the ID the engine will read
→ Concept card: [Flingy](concepts/flingy.md)

State 2 of the Unburrow order follows [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) → [Flingy.dat - Sprite](reference.md#eud-6ca318) to read a sprite ID and calls the engine's circle and bar rebuild. Flingy.dat - Sprite accepts writes over its full 2-byte range.
- Write the target sprite ID (`130`-`516`, one with a non-zero HP bar width) into the Sprite field of that unit's flingy.
- When resizing several units that share the flingy to the same target, count references and restore it once at the end. If different targets for the same flingy arrive at the same time, queue them and process them in turn right after each restore.
- Typical targets: temple `497`/`220` (configured 150, created 148 pixels wide), Command Center/Nexus `252`/`211` (configured 110, created 109 pixels wide), Battlecruiser `225` (73 pixels), Zergling/Interceptor `159`/`193` (19 pixels).

### ③ Straight to Unburrow state 2 — rebuilds only the ring and bars
→ Concept card: [Current order](concepts/current-order.md)

Turn on `0x1000` (this order cannot be interrupted) in [Status Flags](reference.md#cunit-dc) and clear `0x2000` so it finishes in one tick even mid-attack. Then write [Main Order State](reference.md#cunit-4e) `2`, `4` into [Order Signal](reference.md#cunit-4f), [Order Queue Timer](reference.md#cunit-85) `0`, and `118` ([Unburrow](reference.md#dat-orders-118)) into [Main Order ID](reference.md#cunit-4d).
- Entering state 2 directly skips everything state 0 does (Unburrow animation 26, elevation, collision, sound).
- It leaves the main image, animation, [Unit Type](reference.md#cunit-64) and air status alone and immediately rebuilds only [Sprite ID](reference.md#csprite-08) and the SD/HD selection circle, HP bar and dashed ring from the new sprite. The bar width is adjusted at creation and comes out 1-2 pixels narrower than the configured value.
- Writing `0` to [Order Queue Timer](reference.md#cunit-85) in state 3 too returns the unit to its default idle order (or to a user command given during that tick) on the next frame; otherwise it returns 9 frames later. [Movement State](reference.md#cunit-97), zeroed by the path reset, restores itself on the next tick to match ground, air, building or defensive turret.
- No animation change is called, so no rock appears. Once written, the Sprite ID stays after the flingy is restored, through moving, attacking and deselecting and reselecting.

```eps
// ② flingy swap and ③ straight to state 2 in the same tick (one unit, without reference counting)
function morphRing(u, targetSprite) {
    const fid = bread(0x6644F8 + wread(u + 0x64)); // global Units.dat - Graphics (Flingy ID) table
    fidOrig[fid] = wread(0x6CA318 + fid * 2);      // that flingy's field in the global Flingy.dat - Sprite table
    wwrite(0x6CA318 + fid * 2, targetSprite);      // a 130-516 ID with a non-zero HP bar width
    dwwrite(u + 0xDC, (dwread(u + 0xDC) & 0xFFFFDFFF) | 0x1000); // Status Flags: 0x2000 off, 0x1000 on
    bwrite(u + 0x4E, 2);                           // Main Order State 2
    bwrite(u + 0x4F, bread(u + 0x4F) | 4);         // Order Signal 4
    bwrite(u + 0x85, 0);                           // Order Queue Timer
    bwrite(u + 0x4D, 118);                         // Unburrow
}
```

### ④ Restore and correct — getting past the 150-frame reshuffle
Every 150 frames the engine redistributes every unit's [Order Queue Timer](reference.md#cunit-85) over `0`-`7`.
- Every frame, if the order is still `118` in state `2` or `3`, set Order Queue Timer to `0`.
- Once it has moved to state `3`, or died along the way, lower the reference count and restore [Flingy.dat - Sprite](reference.md#eud-6ca318) when it reaches 0.

## Caveats
- **Use only IDs within `130`-`516` that have an HP bar width.** Circle and bar creation uses the Sprite ID minus 130 with no range check, so out-of-range IDs produce wrong values for the HP bar width and selection circle ID, and `517` or above is dangerous because units created in the meantime get nonexistent image IDs. The 210 sprites whose [Sprites.dat - HP Bar Length](reference.md#eud-665e50) is 0 show no HD HP bar, and doodads `387`-`479` as well as `1`-`128` also hit fog-handling exceptions in observer and replay views.
- **Filter out units in risky states beforehand.** Running it on a non-burrowed unit with any of [Matrix Timer](reference.md#cunit-114), [Ensnare Timer](reference.md#cunit-116), [Lockdown Timer](reference.md#cunit-117), [Irradiate Timer](reference.md#cunit-118), [Stasis Timer](reference.md#cunit-119), [Plague Timer](reference.md#cunit-11a), [Maelstrom Timer](reference.md#cunit-124) or [Acid Spore Count](reference.md#cunit-126) active makes it create new overlays on top of the old ones without removing them, leaking the image pool ([Status timers and disable checks](concepts/status-timers.md)). Four special sprites (`140`, `194`, `239`, `489`) call missing animations on 43 buildings and 3 Zerg eggs (`36`, `59`, `97`). Also exclude burrowed, loaded, incomplete and disabled units, turret subunits and buildings that are producing or upgrading.
- **The swapped flingy field is shared by all players.** During the one changed frame (up to two if it overlaps the 150-frame reshuffle), units sharing that flingy (Marine `0` and Raynor's Marine `20`, the Battlecruiser `12` and its four heroes, and so on) that get created or morph through [Unit Morph](reference.md#dat-orders-42) may come out with the temporary sprite. Units already on the field and movement physics are not affected.
- **Units do not flicker even inside a cloaking field.** State 2 clears the free-cloak bit, but units inside an Arbiter's field stay cloaked (manual cloak stays on too), and while that bit is off, Ghosts and Wraiths only spend one frame's worth of energy. The movement path also resets for one tick right after the change.
- **It reverts to stock size whenever the engine resets the sprite.** Zerg burrow and unburrow, siege mode switches, Unit Morph and Zerg building morphs all require applying it again.
