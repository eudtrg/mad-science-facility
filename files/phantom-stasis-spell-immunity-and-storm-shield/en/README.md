# Storm Shield and Iceless Stasis

## What the video shows
- `[J]` The three stock Marines on top are wiped out by Psionic Storm, while the three storm-shielded Marines below take three storms in a row at full health, walk on and kill the High Templar.
- `[K]` A walking Archon and a damaged Siege Tank get iceless stasis. Enemy Marine shots still hit them, but EMP leaves the Archon's shields intact (the stock Archon loses its shields), Irradiate and SCV repair do nothing, and the computer Ghost only turns without firing Lockdown. Once it ends, they can be controlled and repaired again.
- `[L]` An enemy Zealot made invincible by a trigger loses its invincibility in one tick and four Marines kill it.

## Concepts
```
 ① Storm shield       ── a non-zero Storm Timer makes storm damage skip the unit
                          255 × 8 frames ≈ 85 seconds
 ② Iceless stasis     ── writing only the Stasis Timer turns on the spell filter, no invincible bit or ice
        │
        ▼ when done
 ③ One-tick expiry    ── Stasis 1 + Cycle Counter 7 → stock release routine on the next frame
                          UI cleanup + trigger invincible bit cleared
```

### ① Storm shield — storms pass through while the timer runs
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)

When Psionic Storm hits, the engine first checks the target's [Storm Timer](reference.md#cunit-11b). If it is not `0`, it returns without overwriting the value and skips the damage. The timer goes down by 1 every 8-frame cycle.
- With `255`, the unit loses no health even standing in the middle of several storms. The first decrement comes 1 to 8 frames later depending on the current cycle counter, so it lasts 2,033 to 2,040 frames (about 85 seconds at Fastest).
- There is no visible overlay, and normal units keep moving, attacking and being selected. However, the secondary order hallucinations run, order 149 ([Script (Hallucination)](reference.md#dat-orders-149)), also reads this value and treats the unit as dying when it is non-zero.

```eps
function applyStormShield(u, ticks) {
    if (ticks > 255) ticks = 255;
    bwrite(u + 0x11B, ticks);   // Storm Timer
}
```

### ② Iceless stasis — blocks spells while the unit keeps walking
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

A real Stasis Field attaches the ice overlay and sets the invincible bit (`0x04000000`) in [Status Flags](reference.md#cunit-dc). Writing only `2..255` to [Stasis Timer](reference.md#cunit-119) leaves the invincible bit off.
- Normal weapon attacks still hit.
- EMP, single-target spells such as Irradiate, and SCV repair check whether the stasis timer is above 0 and refuse the target. Yamato Gun, Lockdown, Parasite and Spawn Broodlings are outside this check and are not blocked. The Ghost in the demo is a computer unit, so it does not fire Lockdown at a target that is already stopped.
- A real unit that has already started walking on an [Ignore (Normal)](reference.md#dat-orders-6) move keeps walking to its destination.
- In exchange, while the timer runs, that unit's order processing, weapon fire, right-click control, drag selection and detection stop. It suits escort wagons, bosses on a fixed route and forced-march targets, not free combat.

### ③ One-tick expiry — calls the stock release routine right away
Each frame, the status cycle runs when [Cycle Counter](reference.md#cunit-122) goes past `7`. If [Stasis Timer](reference.md#cunit-119) then drops from `1` to `0`, the engine calls its stock stasis release routine.
- That routine cleans up the UI and, for units with bit 29 (`0x20000000`) of [Units.dat - Advanced Flags](reference.md#eud-664080) off, clears the invincible bit in [Status Flags](reference.md#cunit-dc). It returns safely even with no ice overlay.
- So writing [Stasis Timer](reference.md#cunit-119) `1` together with [Cycle Counter](reference.md#cunit-122) `7` makes the release happen on the next tick. The same two fields end iceless stasis and also strip trigger invincibility given by `SetInvincibility`.

```eps
// Used both to end iceless stasis and to strip trigger invincibility
function expireStasisNextTick(u) {
    bwrite(u + 0x119, 1);   // Stasis Timer
    bwrite(u + 0x122, 7);   // Cycle Counter: run the status cycle next frame
}
```

## Caveats
- **A unit under iceless stasis cannot fight on its own.** Orders, firing, right-click control, drag selection and detection stop. If it needs to move and fight, use only the storm shield.
- **Do not write 0 to the Stasis Timer directly.** That skips the UI cleanup after release. To end it, go through the stock expiry with [Stasis Timer](reference.md#cunit-119) `1` and [Cycle Counter](reference.md#cunit-122) `7`.
- **Types that are invincible by design are not stripped.** Stripping works only on trigger invincibility of normal units with bit 29 of [Units.dat - Advanced Flags](reference.md#eud-664080) off. Filter out types with that bit on, such as doors, Disruption Web and Dark Swarm.
- **Use neither on hallucinations.** A hallucination ([Status Flags](reference.md#cunit-dc) bit 30) dies from EMP before the stasis check. And the secondary order hallucinations run, order 149 ([Script (Hallucination)](reference.md#dat-orders-149)), treats the unit as dying while [Storm Timer](reference.md#cunit-11b) is non-zero. Use both only on real units.
