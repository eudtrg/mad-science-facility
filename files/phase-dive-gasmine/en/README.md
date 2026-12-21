# Units That Vanish Mid-Fight and Reappear

## What the video shows
- A Siege Tank (with its turret), Fenix and two Zealots under fire from enemy Dragoons and Marines vanish at once. The enemy fire stops, and the Tank's and Fenix's HP stays the same while they are hidden. Shortly after, the Tank, Fenix and a Zealot reappear in place.
- Fenix and the Zealot squad vanish again and come out next to the Shuttle on the right-hand battlefield, fighting right away.
- Then the squad vanishes on the right and comes back next to the left Shuttle. In the demo map, the entry gas building, the two Shuttles and the off-screen Nexus are invincible.

## Concepts
```
 ① Entry        ── Order Target Unit = completed allied gas building (corner anchor) · Enter/Exit Gas Mine
        │           does not check for a worker or for distance
        ▼
 ② Hide         ── body and turret leave the position index and the screen → collision, vision and targeting cut off
        │           Main Order State 5 · Main Order Timer 37
        ▼ once, before 37 frames pass
 ③ Exit swap    ── Order Target Unit = 0              → free tile around its own spot
        │           Order Target Unit = Shuttle etc.  → free tile toward that unit
        ▼ when the timer hits 0
    comes back out (no gas building check on exit)
```

### ① Entry — sends any combat unit into a gas building
→ Concept card: [Current order](concepts/current-order.md)

The entry step of [Enter/Exit Gas Mine](reference.md#dat-orders-83) only checks that [Order Target Unit](reference.md#cunit-5c) is a completed allied gas building. It does not ask whether the entering unit is a worker or how far away the gas building is.
- Put one allied gas building (Assimilator, Refinery or Extractor) in a map corner and set `0x04000001` (invincible + completed) in its [Status Flags](reference.md#cunit-dc) to use it as the anchor.
- Put the anchor into the hiding unit's Order Target Unit, write [Main Order State](reference.md#cunit-4e) `0` and [Order Queue Timer](reference.md#cunit-85) `0`, then write `83` to [Main Order ID](reference.md#cunit-4d). With the queue timer cleared, it goes in on the next tick instead of waiting 9 frames.

```eps
// Start hiding using a completed allied gas building as the anchor
function startPhaseDive(u, gasAnchor) {
    dwwrite(u + 0x5C, gasAnchor); // Order Target Unit: entry gas building
    bwrite(u + 0x4E, 0);          // Main Order State
    bwrite(u + 0x85, 0);          // Order Queue Timer: right on the next tick
    bwrite(u + 0x4D, 83);         // Enter/Exit Gas Mine
}
```

### ② Hide — drops out of collision, vision and targeting entirely
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Once the check passes, the engine's hide step removes the body and its turret in [Sub Unit](reference.md#cunit-70) from the position index and the screen together. Attacks and aggro aimed at that unit drop at once, it no longer collides with other units, and it takes no damage.
- When hiding finishes, the engine writes `5` to Main Order State and `37` (about 1.5 seconds) to [Main Order Timer](reference.md#cunit-54), and sets `0x800000` in Status Flags. The engine clears that bit when the unit comes back out.
- Main Order Timer is one byte, so a single hide lasts at most `255` frames (about 10.6 seconds). To hide longer, refill it before it reaches 0.

### ③ Exit swap — in place, or next to a distant ally
On the way out, it does not check for a gas building again; it only looks at Order Target Unit. Change that field to something other than the anchor once, right after hiding finishes.
- With `0`, it skips the resource step and spirals around its own current position to come out on a tile where it does not collide.
- Pointing it at a unit unrelated to resources, like a Shuttle, also skips the resource step and releases the unit onto a safe tile toward that exit unit and the allied main base. This turns into a remote exit to a far-off spot.
- Write the hide time into Main Order Timer at the same time. Even if the anchor gas building is destroyed while the unit is hidden, the exit does not look at it again, so a Tank and its turret using the in-place exit still come back.

```eps
// Every frame: swap the exit and hide time once, right after hiding finishes
if (bread(u + 0x4D) == 83 && bread(u + 0x4E) == 5 && dwread(u + 0x5C) == gasAnchor) {
    dwwrite(u + 0x5C, exitAnchorOrZero); // 0 = in place, Shuttle etc. = remote exit
    bwrite(u + 0x54, holdTicks);         // at most 255 frames
}
```

## Caveats
- **Always swap the exit before it comes out.** If Order Target Unit is still the gas building on exit, the step that attaches the gas sac overlay reads the empty overlay table of a non-worker and the game crashes. Check every frame and swap it before the default 37-frame timer runs out. Use hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`).
- **Use the remote exit only for units 32 pixels wide or less.** The exit spot is checked against a single tile, so units like Zealots and Fenix come out reliably. Large units like the Siege Tank (33×33) should only use the in-place exit with `0`.
- **The remote exit needs an allied main building.** At least one allied Nexus, Command Center or Hatchery must be on the map for the exit unit's position to be used.
- **The anchor gas building must be a completed building owned by an ally.** Keep it invincible so it does not get destroyed before units enter.
