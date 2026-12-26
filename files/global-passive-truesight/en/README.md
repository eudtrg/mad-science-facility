# An Overlord That Detects to the Far Corners of the Map

## What the video shows
One P1 Overlord sits in the middle of the map. In the southwest and northeast corners, P1 Marines hold position next to P2's cloaked Dark Templar and burrowed Lurkers.

- With the Overlord left in its normal list and only its sight raised to 255, none of the cloaked units in the corners are revealed.
- After moving it to the revealer list, the Dark Templar and Lurkers in both the southwest and northeast corners are revealed at once and the Marines fire. Meanwhile the area around the Overlord in the middle stays black fog, and a Dark Templar in the fog just above the Overlord stays unseen.
- Moving it back to the normal list hides the corner units again.

## Concepts
```
 Detection update for cloaked/burrowed units (every 31 frames)
   Step 1 ── only active units inside a 352px (11-tile) box  → raising sight does not call detectors beyond 11 tiles
   Step 2 ── the revealer list is walked to the end, no box → ③ a detector placed here is called wherever it is
        │
        ▼ ② detection check
   is the target inside the owner's (P1–P8) normal vision? → non-grounded units reach sight × 32px (255 → 8,160px)

 ② Tile vision painting (including the revealer list)
   sight 12 or more → returns without painting anything → not a single fog tile opens

 ④ Turning off ── move it back to the head of the active list, not blinding
```

### ① Two steps of detection — an 11-tile box and the box-free revealer list
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

An active unit that is cloaked or burrowed recalculates detection each time [Secondary Order Timer](reference.md#cunit-91) goes from `30` to `0`, so every 31 frames.
- Step 1's area search only looks at normal units inside a 352-pixel (11-tile) box. So raising [Units.dat - Sight Range](reference.md#eud-663238) does not even call normal detectors beyond 11 tiles.
- Step 2 walks the entire revealer list from [firstRevealer](reference.md#eud-628434) to the end with no distance box, running the detection check directly on every entry.

### ② Sight 255 — detects far but opens no fog
The detection check confirms the detector is not a hallucination, that it is a valid detector (`0x8000` in [Units.dat - Advanced Flags](reference.md#eud-664080), completed, not disabled or blinded), and that the target is inside the detector owner's normal vision, then compares distance.
- The owner vision check uses an 8-bit shift (`1 << owner`), so if the owner is `8` or higher (P9–P12) it is always `0` and detection fails.
- Grounded buildings (`0x02` in [Status Flags](reference.md#cunit-dc)) are fixed at 224 pixels (7 tiles). Non-grounded units compare against sight × 32 (`255 × 32 = 8,160` pixels) with no cap, and on success write the owner and shared-vision bits into [Visibility Status](reference.md#cunit-e4).
- The tile vision painting every 100 frames also calls vision reveal for the whole revealer list, but if the sight value is `12` or more it returns without writing the fog array. So not one fog tile around the detector opens.
- On the other hand, blindness ([Blind State](reference.md#cunit-123) not 0) returns sight `2`, and the four sight upgrades ignore the table and return `11`. Both are below `12`, so fog leaks and the detection radius shrinks.

```eps
// Back up the sight of a non-building detector type and raise it to 255
function applyTrueSightDat(uid) {
    if (uid >= 228 || uid == 33 || uid == 101) return 0;     // exclude stock revealers
    const f = dwread(0x664080 + uid * 4);                      // Advanced Flags
    if ((f & 0x01) != 0 || (f & 0x10) != 0 || (f & 0x8000) == 0) return 0; // no buildings or subunits, detectors only
    if (savedSight[uid] == 0) savedSight[uid] = bread(0x663238 + uid) + 1;
    bwrite(0x663238 + uid, 255);                               // Sight Range
    return 1;
}
```

### ③ Splicing into the revealer list — only strictly between two anchors
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

Walking the revealer list skips physical movement and its own visibility update, while cooldowns, HP/shield/energy regeneration, status timers, lifetimes, orders, `iscript` animations and [Die](reference.md#dat-orders-0) death handling still run normally every frame just like active units.
- Death cleanup and `RemoveUnit` always assume any unit other than the stock revealers ([Scanner Sweep](reference.md#dat-units-33), [Map Revealer](reference.md#dat-units-101)) is in the active list when unlinking it. So keep two or more living Map Revealer anchors in the revealer list, and splice the detector only strictly between them (a spot where neither neighbor is 0).
- Spliced this way, whether it dies in combat or gets `KillUnit` or `RemoveUnit`, the engine just stitches the neighbor links and reclaims it on its own without damaging the list head or tail pointers.
- When unlinking it from the active list, join its neighbors through [Previous Unit](reference.md#cunit-00) and [Next Unit](reference.md#cunit-04), and if it was the head, set [First Unit Pointer](reference.md#eud-628430) to the next unit. The tail (next is 0) is never unlinked, so keep at least one other living unit in the active list.

```eps
const revHead = dwread(0x628434); if (revHead == 0) return 0; // needs 2+ anchors
const revNext = dwread(revHead + 0x04); if (revNext == 0) return 0;
const next = dwread(u + 0x04); if (next == 0) return 0; // never unlink the active-list tail
const prev = dwread(u + 0x00);
if (prev == 0) { dwwrite(0x628430, next); dwwrite(next + 0x00, 0); } // update the head if it was the head
else { dwwrite(prev + 0x04, next); dwwrite(next + 0x00, prev); }
dwwrite(u + 0x00, revHead); dwwrite(u + 0x04, revNext); // splice between the two anchors
dwwrite(revNext + 0x00, u); dwwrite(revHead + 0x04, u);
```

### ④ Turning off — move it back to the active list, not blind it
To turn it off, unlink the detector from the revealer list and put it back at the head of the active list. Turning it off with [Blind State](reference.md#cunit-123) brings back sight `2` and opens 2 tiles of fog at the detector's spot.
- Before re-linking, clear the six target pointer fields (including those of its subunit) left pointing at units that died or were hidden while it was moved.
- On maps where blindness, sight upgrades or a sight value below `12` can occur while it is moved, check these conditions every frame and move it back to the active list as soon as one hits.

## Caveats
- **The sight table applies to the whole type.** Setting [Units.dat - Sight Range](reference.md#eud-663238) to 255 gives every unit of that type 0 tiles of normal vision. To keep normal Overlord or Observer vision, dedicate a hero detector such as [Yggdrasill (Overlord)](reference.md#dat-units-57) or [Magellan (Science Vessel)](reference.md#dat-units-22), or restore the original value when done.
- **List order is state shared by all players.** The active list head and link order are synced state, so always call it from the same synced trigger on every client.
- **Blindness and sight upgrades open fog.** A Ghost (upgrade `20`), Overlord (`25`), Scout (`41`) or Observer (`38`) with that upgrade at level 1 or higher returns sight `11`, so fog leaks and the detection radius shrinks to 352 pixels. Keep the upgrade at 0, or use types with no exception such as the [Terran Science Vessel](reference.md#dat-units-9), Magellan or Yggdrasill.
- **Only non-grounded detectors owned by P1–P8 work.** Grounded buildings are fixed at 224 pixels, and P9–P12 get a detection bit of 0. The maximum radius is 8,160 pixels, so to cover a whole 256×256 map (8,192 pixels) place the detector near the center. From the center to a corner is about 5,792 pixels.
- **Some things stop while it is moved.** Physical movement and its own visibility update stop, while regeneration and status timers keep running. Avoid moving it while a unit target sits in its queued-order list.
- **Always leave the anchors and a tail.** The revealer list needs two or more living Map Revealer anchors (preferably owned by a player who does not share vision with allies), and the active list needs at least one living unit besides the target detector.
