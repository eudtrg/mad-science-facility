# Vultures That Glide Long or Back Off Facing Forward When They Stop

## What the video shows
The bottom HUD shows the active act and the actual distance each unit travels from the spot where the stop was issued.

- `[J]` **Three-lane comparison**: three Vultures run east to top speed and stop at the same line, marked by a flag above the lanes. The top lane uses stock `14569`, the middle `51200` and the bottom `-38400`. The top one stops short, the middle one glides far, and the bottom one, still facing east, curves slightly and slides back past its starting line. The three resting spots line up for a side-by-side comparison.
- `[K]` **Hit and run**: while an enemy Photon Cannon really fires, two Vultures charge at it and slide back while still facing it (backstep). They then drive past the cannon and glide far out to the other side (drive-by drift). Two Wraiths do the same backstep and drift in the air over the cannon.
- `[L]` **Restore**: with the table restored, the same three lanes start together and all three stop at the same spot. The HUD shows the current table values (`14569 / 21745`) and how many frames the global entry was changed.

## Concepts
```
 Running at top speed (Move Speed = Flingy.dat Top Speed, Flingy Acceleration = table value)
        │ same tick: write Halt Distance · Movement Flags 0x10 on, 0x40 off · Order Queue Timer 0 · Stop
        ▼ next frame
 ① Halt point      ── exact position + travel direction × Halt Distance ÷ 256 px → Target Pos, Movement Flags 0x04
        │
        ├─ ② 51200   ── 200 px ahead: glides at top speed, then brakes at the stock braking distance
        └─ ③ -38400  ── 150 px behind: only the travel direction turns, the facing stays → backs off facing forward
        │
        ▼ the trigger that sees 0x04
 ④ Restore at once ── Vulture 14569 · Wraith 21745; the global entry is changed for one frame per brake
```

### ① Halt point — the table value is read only at exact top speed
→ Concept card: [flingy](concepts/flingy.md) · [Current order](concepts/current-order.md)

[Stop](reference.md#dat-orders-1) runs only on a frame where [Order Queue Timer](reference.md#cunit-85) is `0`, and resets the timer to `8` when it runs. Writing only [Main Order ID](reference.md#cunit-4d) leaves the unit running for 0–8 more frames, so also write `0` to the timer to run the stop on the next frame.
- When it runs on a unit moving by flingy physics ([Flingy Movement Type](reference.md#cunit-27) `0`), it places the halt point `Halt Distance ÷ 256` pixels from the [Halt X Coordinate](reference.md#cunit-2c) exact position along [Velocity Direction 1](reference.md#cunit-23). It stores the point in [Target Pos X](reference.md#cunit-10) and the waypoint, and turns on [Movement Flags](reference.md#cunit-20) `0x04` (braking).
- The distance is read from [Flingy.dat - Halt Distance](reference.md#eud-6c9930) as a signed 4-byte value only when [Move Speed](reference.md#cunit-3c) equals [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) and [Flingy Acceleration](reference.md#cunit-48) equals [Flingy.dat - Acceleration](reference.md#eud-6c9c78). Otherwise it is computed as `v² ÷ (2 × a)`.
- The stock values are that formula at top speed: Vulture `1707² ÷ 200 = 14569` (57 px), Wraith `1707² ÷ 134 = 21745` (85 px).
- The entry is not copied into the unit; it is read from the table on every lookup, so it applies at once to units already running.

```eps
// Issue a stop to u running at top speed, with halt distance halt (1/256 px, may be negative)
function requestHalt(u, halt) {
    const fid = wread(u + 0x24);                        // Flingy ID
    dwwrite(0x6C9930 + fid * 4, halt);                  // Flingy.dat - Halt Distance
    bwrite(u + 0x20, (bread(u + 0x20) | 0x10) & 0xBF);  // skip the per-frame brake check
    bwrite(u + 0x4E, 0);                                // Main Order State
    bwrite(u + 0x85, 0);                                // Order Queue Timer: run next frame
    bwrite(u + 0x4D, 1);                                // Stop
}
```

### ② 51200 — glides at top speed to a far halt point
With `51200` the halt point sits 200 px ahead. The movement update brakes only when the remaining distance is at most the halt distance, and by then the table is back to its stock value.
- While the remaining distance is longer than the stock braking distance (57 px), the unit keeps top speed and glides.
- Inside 57 px it brakes like stock and stops exactly on the halt point.
- Stopping before top speed (while accelerating) skips the table, so even with `51200` it stops short.

### ③ -38400 — backs off to a point behind while facing forward
With `-38400` the halt point sits 150 px behind, opposite the travel direction. Speed is clamped to `0`–top speed, so the unit does not move at negative speed; its direction turns around instead.
- A braking (`0x04`) unit moves directly without pathfinding. Only [Current Direction 2](reference.md#cunit-4a) (travel direction) turns toward the halt point, by half of [Flingy Turn Radius](reference.md#cunit-22) each frame. For Vultures and Wraiths that is `20/256` per frame, a half turn in about 6 frames.
- [Current Direction 1](reference.md#cunit-21) (facing) skips its update while moving bit `0x02` is on and turn-needed bit `0x01` is off. A unit that was running straight has `0x01` off, so its facing stays.
- On arrival, the next target point ([Next Target Waypoint X](reference.md#cunit-1c)) is the halt point itself, so the unit does not turn around. The result is a small curve backward, ending at rest still facing forward.
- The movement update's brake check compares the remaining distance with the halt distance as unsigned numbers. Running at top speed while the entry is negative makes that check true every frame, so speed bounces between `1607` and `1707`. If the stop runs at `1607`, the table is skipped and the unit stops forward. That is why [Movement Flags](reference.md#cunit-20) `0x10` is turned on and `0x40` off from the stop tick, skipping that check. The stop clears both bits by itself.

### ④ Restore at once — the global entry changes for one frame
The halt point stays in the unit's [Target Pos X](reference.md#cunit-10). Restoring the original value on the trigger that sees `0x04` still lets the glide and the backstep play out in full.
- In the demo, each brake changes the global entry for one frame. The `[L]` HUD shows the running total.
- A flingy ID can hold only one value per frame. The three lanes start 20 ticks apart so their three values are written in turn. The Vulture (`88`) and Wraith (`80`) entries are separate, so they are written independently in the same frame.

```eps
// Call every frame from the frame after the request: 1 once the halt point is fixed
function isHaltFixed(u) {
    if ((bread(u + 0x20) & 0x04) != 0) return 1;        // braking: the point is in Target Pos
    if (bread(u + 0x4D) != 1) return 1;                 // Stop already finished
    bwrite(u + 0x20, (bread(u + 0x20) | 0x10) & 0xBF);  // not yet: hold top speed
    bwrite(u + 0x85, 0);
    return 0;
}
// As soon as it returns 1: dwwrite(0x6C9930 + fid * 4, original);  (Vulture 14569 · Wraith 21745)
```

## Caveats
- **It works only on units that move by flingy physics.** Units with [Flingy Movement Type](reference.md#cunit-27) `2`, such as Marines, Zealots and Goliaths, never read this entry. Units sharing a flingy row change together: the Vulture row is shared with [Jim Raynor](reference.md#dat-units-19), the Wraith row with [Tom Kazansky](reference.md#dat-units-21).
- **The table is skipped when top speed differs from it.** Units whose [Flingy Top Speed](reference.md#cunit-34) was changed by [Ion Thrusters](reference.md#dat-upgrades-17), Stim Packs or Ensnare, or whose [Flingy Acceleration](reference.md#cunit-48) was written separately, stop by `v² ÷ (2 × a)`.
- **While changed, the whole flingy row is affected.** Other units of that type running at top speed that frame use the value in their brake check and in attack range checks while moving. Restore it within one frame.
- **The backstep curves up to about 27 px sideways.** Backing off from an eastward run curves north, from a westward run curves south. Keep that side and the path to the halt point clear.
- **Run it in a synced section.** It changes a global table and unit movement, so every player must write the same values on the same tick to avoid a desync. It needs per-frame checks, so use it with hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`).
