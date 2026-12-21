# A Unit Each Player Sees Differently

## What the video shows
The P1 and P2 screens are compared side by side.

- Part 1: A normal fight. The enemy Marine is visible on both screens and P1's units fire at it.
- Part 2: The enemy Marine disappears from P1's screen only. It stands right next to a P1 Observer yet stays unseen and P1's units do not fire, while P2's screen still shows it. Cutting the link brings it back on P1's screen and the fight resumes.
- Part 3: All enemies are hidden in unexplored black fog, then one target appears with its minimap dot on P1's screen only. P2's screen stays black fog throughout. Turning it off sends the target back into the fog.

## Concepts
```
 ① Dummy setup          ── create a 0-tile-sight P8 air dummy (Kakaru) in a corner; turn on the subunit bit and 1×1 size
        │
        ▼ creation order
 ② Dummy at the tail    ── create the target after the dummy so the target comes first and the dummy later in the active list
        │
        ▼ every frame's vision update
 ③ Visibility mask copy ── link the target into the dummy's Sub Unit and the vision of the dummy's 1×1 tile is copied into the target's visibility bits
        │
 ④ Sample tile vision   ── whose Map Revealer sits on that tile decides who sees the target
```

### ① Dummy setup — a 0-tile-sight air dummy
Use [Kakaru (Twilight Critter)](reference.md#dat-units-94) as the dummy. Order matters.
- Set cell 94 of [Units.dat - Sight Range](reference.md#eud-663238) to `12`. The engine skips sight projection for sight values of 12 or more, so the dummy has 0 tiles of sight.
- With the subunit bit still off, create P8 dummy `d` on a 1-tile spot in a corner.
- Right after, turn on `0x10` (subunit) in cell 94 of [Units.dat - Advanced Flags](reference.md#eud-664080), and set cell 94 of [Units.dat - Building Dimensions](reference.md#eud-662860) to `0x00010001` so it reads vision from a single 1×1 tile.
- To keep the dummy from wandering, pin [Main Order ID](reference.md#cunit-4d) to `23` ([Nothing 2 (Normal)](reference.md#dat-orders-23)), [Movement State](reference.md#cunit-97) to `6` and [Flingy Top Speed](reference.md#cunit-34) to `0`, and set `0x04000000` (invincible) in [Status Flags](reference.md#cunit-dc).

### ② Dummy at the tail — create the target after the dummy
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

- First of all, create a head sentinel: one fixed unit that holds the front of the active list (for example a P1 [Protoss Observer](reference.md#dat-units-84)).
- New units are inserted right behind the [First Unit Pointer](reference.md#eud-628430) head. Create target `h` after dummy `d`, and the list has `h` first and `d` behind it (toward [Next Unit](reference.md#cunit-04)).
- So every frame `d` writes `h`'s visibility mask last. Read a new unit's slot address from [First Empty Unit](reference.md#eud-628438) right before creating it.

### ③ Visibility mask copy — only the vision update ignores the subunit bit
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

A unit sprite's per-player 8-bit visibility mask ([Visibility Flags](reference.md#csprite-0c)) cannot be written directly with EUDs. But the engine's vision update step does not check the subunit bit, and copies the vision mask of the dummy's 1×1 tile straight into the Visibility Flags of the unit the dummy's [Sub Unit](reference.md#cunit-70) points to.
- The movement snap, order and animation steps, on the other hand, skip the Sub Unit of a dummy with `0x10` set.
- So `d` stays in its corner without touching `h`'s position or combat, and only splits the things that use the visibility mask per player: drawing, minimap dots and auto-targeting.

```eps
// every frame (hyper triggers)
if (bread(d + 0x4D) != 23) { bwrite(d + 0x4D, 23); bwrite(d + 0x97, 6); }
if (d != 0 && h != 0 && wread(d + 0x64) == 94
    && bread(h + 0x4D) != 0 && dwread(h + 0x08) != 0 && dwread(h + 0x0C) != 0)
    dwwrite(d + 0x70, h);      // Sub Unit = target: copy visibility mask
else if (d != 0)
    dwwrite(d + 0x70, 0);      // target died: unlink right away
```

### ④ Sample tile vision — pick who sees it with a Map Revealer
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

On the dummy's corner tile, place a [Map Revealer](reference.md#dat-units-101) only for the players who should see the target.
- With only a P2 revealer, the target vanishes for P1. Even right next to a detector it drops off the screen and minimap with no cloak shimmer, and out of P1 units' auto-attack targets.
- With only a P1 revealer, P1 gets a black-fog x-ray. Unexplored black fog stays dark, and just the one target shows on top of it with its minimap dot.
- Cutting the link restores the original vision state next frame.

## Caveats
- **Run the death guard every frame.** If the link stays for even one frame after the target dies or loses its sprite (any of [Main Order ID](reference.md#cunit-4d), [HP](reference.md#cunit-08) or [Sprite](reference.md#cunit-0c) is `0`), the game crashes. Use it with hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`).
- **Make the dummy's owner P8.** `CreateUnit` only creates for P1–P8. Creating for P9–P12 is skipped, and the slot address read in advance no longer matches. Keep P8 allied ([Player Alliances](reference.md#game-e544)) with both sides so the dummy is not attacked.
- **Keep the creation order and the moment the bit turns on.** Sentinel → dummy without the subunit bit → turn on bit and size → target. If the target is created before the dummy, the unit that writes last changes.
- **Use the black-fog x-ray only on non-building, non-resource units.** Buildings and resources spawn new fog afterimage sprites. In HD, black-fog lighting darkens the unit body, so mostly the minimap dot and team-color outline may show.
- **One dummy handles one target.** For several targets, stack as many dummies on the same corner tile. Kakaru's Units.dat values change for the whole map, so do not use Kakaru for anything else in that map.
