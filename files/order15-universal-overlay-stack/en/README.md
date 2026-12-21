# Overlays Stacked Layer by Layer on Any Unit

## What the video shows
The Marine, Zealot and Battlecruiser on the left are stock; the same three on the right get stacked overlays.

- Each press of `[J]` adds one layer to the three on the right: the Dark Archon's crimson swirl → the Defensive Matrix's teal shield → an orange flame → a Science Vessel radar.
- `[K]`: the three on the right turn north and fire at the targets in the middle (an Overlord and a Pylon). The radar turns with the body, and no rocks appear while they move and shoot. The on-screen text is the number of stacked layers.

## Concepts
```
 ① Set three table fields  ── infested type = original type · that type's construction graphic = the image · that image's full iscript = 0
 ② One-frame Command Center ── type to Command Center, HP below half, hallucination bit and self-target, then the infest order
        │
        ▼ infestation completes
 ③ One layer               ── the engine restores the type and puts the construction graphic over the body
        │
        ▼ very start of the next frame
 ④ Restore                 ── restore the three table fields, HP and the hallucination bit → only the layer remains
```

### ① Set three table fields — make the infestation result "original type + chosen graphic"
The [Building Is Being Infested](reference.md#dat-orders-15) order, used when a Queen infests a Command Center below half HP, changes the target to the type in [Units.dat - Infestation Unit](reference.md#eud-664980) the moment infestation ends, and attaches that type's [Units.dat - Construction Animation](reference.md#eud-6610b0) graphic on top of the body sprite. This technique borrows that path for one frame.
- Write the target's original type ID into the Command Center entry of Infestation Unit.
- Write the stock image ID to attach (`0`-`998`) into that original type's Construction Animation.
- Set that image's [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `0`. The new image is stamped "ignore everything but Init and Death," so even rotating turrets with no attack or move animations (`261`, `235` and so on) leave no rock when the body moves or fires.

```eps
// Three global table fields (restored at the very start of the next frame)
function prepareOverlayTables(uid, imgId) {
    wwrite(0x664980, uid);              // fixed Command Center (106) entry of the Units.dat - Infestation Unit table = original type
    dwwrite(0x6610B0 + uid * 4, imgId); // original type's entry in the Units.dat - Construction Animation table = image to attach
    bwrite(0x66D4D8 + imgId, 0);        // that image's entry in the Images.dat - Use Full Iscript table = 0
}
```

### ② One-frame Command Center — the disguise that gets through the infest path
→ Concept card: [Temporary unit type swap](concepts/type-swap.md) · [Current order](concepts/current-order.md)

- Set [Unit Type](reference.md#cunit-64) to `106` (Command Center).
- Infestation needs HP below half, so if [HP](reference.md#cunit-08) is 748 or more (by the stock Command Center), lower it briefly to a quarter of the Command Center's [Units.dat - Max HP](reference.md#eud-662350) (at least 1).
- Turn on the hallucination bit (`0x40000000`) in [Status Flags](reference.md#cunit-dc). All five of the engine's supply, score and unit-count paths bail out at the entrance, so stats and supply do not budge.
- Put the unit itself in [Order Target Unit](reference.md#cunit-5c). The ownership and team-color change sees the same owner and just leaves, so there is no deselection and no change to player lists.
- Write [Remaining Build Time](reference.md#cunit-ac) `0`, [Main Order State](reference.md#cunit-4e) `2` and [Order Queue Timer](reference.md#cunit-85) `0`, then `15` into [Main Order ID](reference.md#cunit-4d). It goes straight to the infestation-complete step with no wait.

```eps
function attachOverlay(u, imgId) {
    prepareOverlayTables(wread(u + 0x64), imgId);            // ①
    const ccHalf = dwread(0x662350 + 106 * 4) / 2;           // half the Command Center entry in the global Units.dat - Max HP table
    if (dwread(u + 0x08) + 512 >= ccHalf) dwwrite(u + 0x08, ccHalf / 2); // HP below half
    wwrite(u + 0x64, 106);                                   // Unit Type: Command Center
    dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x40000000);        // Status Flags: hallucination bit
    dwwrite(u + 0x5C, u);                                    // Order Target Unit: itself
    wwrite(u + 0xAC, 0);                                     // Remaining Build Time
    bwrite(u + 0x4E, 2);                                     // Main Order State 2
    bwrite(u + 0x85, 0);                                     // Order Queue Timer
    bwrite(u + 0x4D, 15);                                    // Building Is Being Infested
}
```

### ③ One layer — the engine restores the type and adds the graphic by itself
→ Concept card: [Images and iscript](concepts/iscript.md)

The infestation-complete step changes the unit type to the Infestation Unit value (the original type) and attaches that type's Construction Animation image on top of the body.
- The new image is inserted right in front of the body's main image, so it is always drawn above the body. Layers attached earlier end up on top.
- Rotating images whose [Images.dat - Graphics Turns](reference.md#eud-66e860) is `1` (radar `261` and others) turn through 32 directions along with the body.
- When the unit dies by `KillUnit`, each layer runs its Death and returns to the pool; with `RemoveUnit`, every layer is reclaimed at once.

### ④ Restore — undo it at the very start of the next frame
The infestation-complete step overwrites HP with the maximum, so at the very start of the next frame's triggers, restore the original HP, the hallucination bit and the three table fields. Only the one layer stays.

## Caveats
- **The three table fields are shared by all players and units.** During that one frame, another Command Center on the map that finishes a Queen infestation may turn into the temporary type, and a building of that type that starts construction may use the temporary graphic. If the same image is newly created elsewhere during the frame you attach an image whose stock Use Full Iscript is `1` (`261`, `235` and others), the "Init and Death only" mark gets copied there too.
- **Attach only one layer to one unit per frame.** They all share the one Infestation Unit field. To stack several layers on several units, queue them one unit per frame (three units with four layers take 12 frames, about 0.5 seconds).
- **Filter out units that must not get overlays.** Vultures read the mine count in [Vulture - Spider Mines](reference.md#cunit-c0) as an address and crash the game, and Carriers and Reavers get their hangar list in the same field corrupted ([Transport slots and subunits](concepts/transport-and-subunits.md)). Landed buildings either freeze because the Pylon list loops back on itself, or, for the Bunker and 17 other types, spawn a rock at animation 20. Tank and Goliath turret subunits call each other until the game crashes. Also skip units with an active [Build Queue 1](reference.md#cunit-98) and units with [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124) running.
- **Pick images whose Init loops forever and whose Death ends with `end`.** That way nothing is left behind on death. Safe examples: `983` (Dark Archon crimson swirl), `371` (Defensive Matrix teal shield), `450` (orange flame), `380` (Irradiate green cloud), `359` (Protoss glowing ring), `261` (32-direction Science Vessel radar), `235` (32-direction Goliath turret).
- **Queued commands are cleared right after attaching.** The target switches to its default idle order ([Units.dat - Idle Order](reference.md#eud-664898)), so give move and attack commands after attaching is done.
