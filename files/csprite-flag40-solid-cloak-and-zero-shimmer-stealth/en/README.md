# Solid Cloaking and Shimmerless Stealth

## What the video shows
- `[J]`: on the left is a Wraith cloaked the stock way with a blue shimmer; in the center and on the right are a Wraith and a Zealot cloaked while still opaque in full color. The patrolling enemy Marine cannot attack even the full-color ones and walks past.
- `[K]`: from the enemy's view, the stock cloaked Wraith on the left still shows a blue shimmer, but the center Wraith is gone completely, and the Science Vessel on the right has lost its hull with only the radar dome floating.
- `[L]`: the center Wraith and the Vessel hull pop out of thin air in one tick; pressing again sends them back into shimmerless stealth. The stock cloaked Wraith stays cloaked throughout.

## Concepts
```
 ① 3-tick stamp       ── step the Spider Mine order through states 2, 4, 5 one tick each to plant the sprite's cloak-opaque bit, exit at T+3
        │
        ▼
 ② Cloak list entry   ── set the secondary order to Cloak to put the unit on the engine's cloak list
        │                  allies see it opaque in full color; undetected enemies cannot attack (mode A)
        ▼ next tick Images.dat - Draw If Cloaked = 0
 ③ Shimmerless stealth ── that image alone vanishes to 0px on undetected enemies' screens; parts can be picked too (modes B, C)
        │
        ▼ burrowed bit + secondary order Decloak for 1 tick
 ④ Synced materialize ── every client clears the hide bit and lifts the cloak → repeat from ②
```

### ① 3-tick stamp — plant the bit without writing sprite fields
→ Concept card: [Current order](concepts/current-order.md)

Writing a sprite's [Draw Flags](reference.md#csprite-0e) directly only reaches a separate copy, never actual drawing. Instead, stepping order 20 ([Script (Spider Mine)](reference.md#dat-orders-20)) through its states one tick at a time makes the engine plant the cloak-opaque bit (`0x40`) itself.
- T: [Main Order State](reference.md#cunit-4e) `2`, add `0x04` to [Order Signal](reference.md#cunit-4f), [Order Queue Timer](reference.md#cunit-85) `0`, [Main Order ID](reference.md#cunit-4d) `20`. State `2` sets the sprite's `0x40` bit and puts the unit on the engine's cloak list.
- T+1: state `4`, add `0x04` to Order Signal, [Order Target Unit](reference.md#cunit-5c) `0`, Order Queue Timer `0`. State `4` restores the briefly lowered elevation, so air units do not drop.
- T+2: state `5`, Order Target Unit `0`, Order Queue Timer `0`. State `5` cleans up temporary status bits while the sprite's `0x40` bit and image list stay intact.
- T+3: exit the order with Main Order ID `23` and state `0`. With this step, even air units move and fight normally with no altitude loss.

```eps
// T: order 20 state 2 sets the sprite's 0x40 bit and puts the unit on the cloak list
function stampTick0(u) {
    bwrite(u + 0x4E, 2);                   // Main Order State
    bwrite(u + 0x4F, bread(u + 0x4F) | 4); // add 0x04 to Order Signal
    bwrite(u + 0x85, 0);                   // Order Queue Timer
    bwrite(u + 0x4D, 20);                  // Main Order ID: Script (Spider Mine)
}
// T+1 is state 4, T+2 is state 5, T+3 exits with Main Order ID 23 and state 0
```

### ② Cloak list entry — full color to allies, untargetable to enemies
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)
- Set the stamped unit's [Secondary Order ID](reference.md#cunit-a6) to `109` ([Cloak](reference.md#dat-orders-109)) to put it on the engine's cloak list.
- On the next tick, write `0x80000000` to [Visibility Status](reference.md#cunit-e4) and `0` to [Secondary Order Timer](reference.md#cunit-91) to force the cloak visibility update to run again that same tick.
- The cloak visibility update draws units with the sprite `0x40` bit as normal opaque (draw function `0`) on the owner's and allies' screens. The Wraith (`8`) and Zealot (`65`) look full color while undetected enemies cannot attack them (mode A).
- Mode A does not change a single byte of [Images.dat - Draw If Cloaked](reference.md#eud-667718).

### ③ Shimmerless stealth — erase each image on enemy screens
→ Concept card: [Images and iscript](concepts/iscript.md) · [Transport slots and subunits](concepts/transport-and-subunits.md)

On undetected enemies' screens, each image's [Images.dat - Draw If Cloaked](reference.md#eud-667718) is checked, and images with `0` get the image hide bit. An image with the hide bit is skipped entirely at the front of the shared HD and SD drawing stage, so not even a blue shimmer remains (mode B).
- Do the `109` entry from ② first while Draw If Cloaked is `1`, then on the next tick lower the body image's value to `0` and force the update with Visibility Status and Secondary Order Timer.
- Find the body image number through [Unit Type](reference.md#cunit-64) → [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) → [Flingy.dat - Sprite](reference.md#eud-6ca318) → [Sprites.dat - Image](reference.md#eud-666160).
- Erasing parts only (mode C): for the Science Vessel (`9`), hull `260` at `0` and radar dome `261` at `1` make only the hull vanish while the dome floats. The Archon (`68`) splits the same way with `134` `0`, `135` `1`, `136` `0`.
- The Siege Tank turret (image `251`) belongs to a separate subunit, not the body, so it cannot be split this way. Filter out units with a [Sub Unit](reference.md#cunit-70) and the tank family.

```eps
// Tick 1 (②): register secondary order Cloak while Draw If Cloaked is 1
function beginCloakRegister(u) {
    bwrite(u + 0xA6, 109);         // Secondary Order ID: Cloak
}

// Tick 2: lower only the body image in the global Images.dat - Draw If Cloaked table, force the update
function triggerZeroShimmer(u, bodyImg) {
    bwrite(0x667718 + bodyImg, 0); // 0px on undetected enemy screens (mode B)
    dwwrite(u + 0xE4, 0x80000000); // Visibility Status
    bwrite(u + 0x91, 0);           // Secondary Order Timer
}
```

### ④ Synced materialize — appear out of thin air in one tick
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

- With Draw If Cloaked kept at `0`, for one tick set the burrowed bit `0x10` in [Status Flags](reference.md#cunit-dc) and set Secondary Order ID to `110` ([Decloak](reference.md#dat-orders-110)).
- The decloak path clears the image hide bit identically on every client, removes the unit from the cloak list and sets the secondary order back to `23`.
- On the next tick, clear the burrowed bit and restore Draw If Cloaked to its stock `1`. From there, start again at the `109` entry in ② to hide and reappear as many times as needed.

## Caveats
- **Draw If Cloaked is shared by every unit using that image.** It applies to all players and every unit type using the same image number. Mode A does not touch this table and has no global side effects; values lowered to `0` in modes B and C must be restored to the stock `1` right after materializing or when the scene ends.
- **Keep the entry order.** Both when first hiding and when hiding again, register with secondary order `109` one tick earlier while Draw If Cloaked is `1`, and lower it to `0` on the next tick.
- **Always exit the order at T+3 after stamping, and keep ground enemies out of range on the state `2` tick.** If T+3 exit is skipped, the burrow animation (`25`) triggers on the next order turn. That turn comes 9 frames later unless Order Queue Timer is set to `0`. Units that accept every animation get this animation. For example, the Science Vessel and Zealot stop drawing their body with a rock 124px above, and the Wraith reads past the iscript file. If a ground enemy is within seek range on the state `2` tick, the engine continues into state `3` on the same tick, clears the planted bit back off and requests animation `26`. A Zealot's seek range is 3 tiles; in that case, even after exiting to order `23`, it plays its death graphic once and its body image ends 14 ticks later.
- **Do not use units with subunits for part splitting.** Units with a separately attached turret, like the Siege Tank, cannot have hull and turret split as images of one unit.
- **Even when detected, it stays at 0px on enemy screens.** If a cloaked unit enters an enemy detector's range, the detection redraw does not clear the image hide bit. To be seen by enemies again, always go through the materialize step in ④.
