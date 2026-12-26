# Spell Overlays That Take Hold of Their Hosts

## What the video shows
In three lanes, the upper unit is hit by a spell and the lower one is a comparison; both start from the same line and move east.

- The SCV hit by Optical Flare keeps spinning clockwise and gets much less far than the SCV below.
- The Vulture hit by Irradiate stops near the start line without taking damage, while the Vulture below reaches the finish.
- The Overlord under Defensive Matrix dashes back and forth more than nine times faster than the one below, leaving Scarab trails. After the demo, the stage stays open.

## Concepts
```
 unit frame update ── keeps "the unit being processed" set while running the iscript of every image on its sprite
        │              (status overlays included)
        ▼
 overlay's Images.dat - Iscript ID ← a stock unit script
        │  that script's turn, speed and move commands act directly on the host unit
        ▼
 ① Optical Flare 976, 978 → 120 (Missile Turret)       clockwise spin every frame + waypoint reset
 ② Irradiate 380–382 → 92 (Siege Mode Tank)            top speed 0
 ③ Defensive Matrix 371–373 → 160 (Scarab)              top speed 2048 while moving + trails
```

### Why an overlay moves its host
→ Concept card: [Images and iscript](concepts/iscript.md)

The routine that updates living units keeps the unit being processed in the global context while it runs the iscript of every image attached to that unit's sprite. Changing [Images.dat - Iscript ID](reference.md#eud-66ec48) of an overlay that a status spell attaches to a stock unit script makes that script's move and turn commands apply directly to the host unit.
- The overlay size is picked by the medium (`0x02000000`) and large (`0x04000000`) bits of [Units.dat - Advanced Flags](reference.md#eud-664080). SCVs (`7`) and Vultures (`2`) are small (Optical `976`, Irradiate `380`); the Overlord (`42`) is medium (Defensive Matrix `372`).
- Write `0` to [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) first, then change the script number. Back up the original values once, on the first change.

```eps
function applyOverlaySlot(slot, img, scr, full) {
    if (bakSaved[slot] == 0) {                       // back up originals once
        bakIsc[slot] = dwread(0x66EC48 + img * 4);
        bakFull[slot] = bread(0x66D4D8 + img);
        bakSaved[slot] = 1;
    }
    bwrite(0x66D4D8 + img, 0);                       // turn Use Full Iscript off first
    dwwrite(0x66EC48 + img * 4, scr);                // swap the Iscript ID
    if (full != 0) bwrite(0x66D4D8 + img, 1);        // turn on if the move animation is needed
}
```

### ① Optical Flare — spinning in place
Script `120` (the stock Missile Turret) waits 1 frame, then repeats `turn1cwise` every frame.
- When the host's [Order Target Unit](reference.md#cunit-5c) is `0`, it turns the body and movement direction `+8` clockwise every frame and overwrites [Next Target Waypoint X](reference.md#cunit-1c) and Y with the current position, cutting straight-line acceleration again and again. Straight movement slows to under half the stock speed.
- With [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) at `0`, animation requests other than init and death are blocked. No rock from undeclared animations appears and attack commands are not disturbed.

### ② Irradiate — stopping flingy-controlled units
→ Concept card: [Flingy](concepts/flingy.md)

Script `92` (the stock Siege Mode Tank) writes `0` to [Flingy Top Speed](reference.md#cunit-34) with `setflspeed 0` after 1 frame.
- Units whose [Flingy Movement Type](reference.md#cunit-27) is `0` (flingy control: Vultures, workers, air units and so on) have their current speed capped at top speed every frame and stop. Mechanical units take `0` damage from Irradiate, so they just stop moving without being hurt.
- Units whose [Flingy Movement Type](reference.md#cunit-27) is `2` (iscript-driven walkers such as Marines, Zealots and Zerglings) never read top speed, so they do not stop.
- This script also sends one transform-complete signal 64 frames after attaching, so a Siege Mode Tank returning to tank mode finishes transforming early.

### ③ Defensive Matrix — a dash more than nine times faster
Script `160` (the stock Scarab) needs [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) set to `1` so the move animation gets through. From the moment the unit starts moving, it then runs `setflspeed 2048`, `move 16` and trail creation every frame.
- `move 16` skips the first-frame acceleration delay and [Flingy Top Speed](reference.md#cunit-34) is capped at `2048` (8.00 pixels per frame). That is 9.62 times the Overlord's stock speed of `213` (0.83 pixels per frame), reached instantly.
- The trail is the Scarab trail, which disappears on its own after 8 frames.

### Restoring stock speed
When Irradiate or Defensive Matrix ends or is removed, only the overlay is taken away and [Flingy Top Speed](reference.md#cunit-34) is not recalculated. Read [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) through the unit's [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8), apply [Stim Timer](reference.md#cunit-115), the `0x10000000` bit of [Status Flags](reference.md#cunit-dc) (speed upgrade) and [Ensnare Timer](reference.md#cunit-116), and write it back.

## Caveats
- **The changed tables are shared by the whole map.** [Images.dat - Iscript ID](reference.md#eud-66ec48) and [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) are global tables with one entry per image, so they apply to the same spell's same-size overlay for every player. Restore the backed-up values when done.
- **Never change the medium Optical Flare `977`.** The stock Optical Flare explosion script creates `977` directly on the bullet sprite (in a context where the unit being processed is `0`), so changing it crashes the game immediately. Change only the small `976` and large `978`.
- **Use the Defensive Matrix dash only on 5 non-attacking, non-casting units.** Script `160` needs the full script turned on, but its attack, cast, burrow and special-state animations are empty or call the Scarab explosion weapon. Apply it only to the Dropship (`11`), Overlord (`42`), Shuttle (`69`), Carrier (`72`) and Observer (`84`), and change only the overlay sizes you need to protect units of other sizes.
- **It does not work on units with subunits.** With a [Sub Unit](reference.md#cunit-70), as on Siege Tanks and Goliaths, the overlay attaches to the turret sprite and does not act on the body.
- **Some things linger after removal.** The Optical Flare spin stays until the unit dies, because Restoration only clears the blind bit and leaves the overlay. Irradiate and Defensive Matrix need speed restored by hand when they end, and the shadow image (`255`) Irradiate creates stays until the unit dies.
