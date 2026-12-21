# An 8-Slot Click Inventory in the Hero's Status Panel

## What the video shows
One Marine hero's status panel holds slots shaped like a Siege Tank (2×2), a Vulture (1×2), and a Medic and a Firebat (1×1).

- As Zerglings and Hydralisks close in, clicking a slot kills them, and the Medic slot refills the hero's health. Clicking a slot never drops the unit beside the hero; it stays in the status panel slot.
- Clicking slots many times in quick succession gets an immediate response every time.
- When a slot unit loses health, the slot color shifts green → yellow → red at once.

## Concepts
```
 ① Transport panel   ── the hero's panel draws eight passenger slots like a transport
 ② Boarding          ── four units acting as items board the hero
        │
        ▼ once all are aboard
 ③ Transport swap    ── the four units' transport becomes a bunker placed in a corner
        │
        ▼ a slot is clicked
    the unload goes down the bunker's path: the hero's slot stays, only that unit's transport becomes 0
        │
        ▼ next frame
 ④ Re-arm            ── seeing transport 0, put the transport back to the bunker and then run the slot effect
 ⑤ Slot color        ── the slot unit's health is the slot color
```

### ① Transport panel — makes the hero draw passenger slots
- In [Unit Information](reference.md#eud-5193a0), copy the Dropship (`11`) row's status panel check and draw values into the hero's row. These two fields only accept values stock units use.
- Set the hero's [Units.dat - Transport Space Provided](reference.md#eud-660988) to `8` to open eight slots.
- The item units' [Units.dat - Transport Space Required](reference.md#eud-664410) sets the slot size: `4` is 2×2, `2` is 1×2, `1` is 1×1. Pick them to add up to 8.

```eps
// Patch the hero type's row in the global Unit Information table (12 bytes per type) and Units.dat
function enableHeroTransportUi(heroUid) {
    const info = 0x5193A0;
    dwwrite(info + heroUid * 12 + 4, dwread(info + 11 * 12 + 4)); // Dropship (11) panel check
    dwwrite(info + heroUid * 12 + 8, dwread(info + 11 * 12 + 8)); // Dropship (11) panel draw
    bwrite(0x660988 + heroUid, 8); // Transport Space Provided: 8 slots
}
```

### ② Boarding — loads the item units into the hero
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)
- Give each item unit the hero as [Order Target Unit](reference.md#cunit-5c) and the [Move/Enter Transport](reference.md#dat-orders-92) order.
- When all four have the hero as [Connected Unit](reference.md#cunit-80), they are aboard, and the hero's passenger slots from [Loaded Unit Index 1](reference.md#cunit-b0) are filled.

### ③ Transport swap — keeps the hero's slot while signaling the click
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
The panel draws from the hero's passenger slots only, while the unload on a slot click checks that unit's [Connected Unit](reference.md#cunit-80), in-transport bit and owner.
- Once aboard, set the four units' [Connected Unit](reference.md#cunit-80) to a bunker in a corner of the map. That bunker's [Units.dat - Transport Space Provided](reference.md#eud-660988) is `0`.
- A slot click sends the unload down the bunker's path. As a ground-building unload, it skips the transport's 15-frame unload wait, and with the bunker's space at `0` it also skips searching the bunker's slots.
- On the first click the proxy unit steps out beside the corner bunker, while the hero's passenger slot stays intact and only that unit's [Connected Unit](reference.md#cunit-80) becomes `0`. The unload command reaches every player alike, so this `0` is a click signal everyone shares.

### ④ Re-arm — ready again after every click
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
Every frame while the hero is alive, check the four units' [Connected Unit](reference.md#cunit-80). For a unit at `0`:
- Set [Connected Unit](reference.md#cunit-80) back to the bunker, turn on the in-transport bit `0x40` in [Status Flags](reference.md#cunit-dc), set [Main Order ID](reference.md#cunit-4d) to [Nothing 2 (Normal)](reference.md#dat-orders-23) and [Main Order State](reference.md#cunit-4e) to `0`, then run that slot's effect.

```eps
// Call every frame for each item unit. 1 means its slot was clicked
function pollAndRearmSlot(hero, pad, item) {
    if (bread(hero + 0x4D) == 0) return 0;  // hero dead: skip
    if (dwread(item + 0x80) != 0) return 0; // not clicked yet
    dwwrite(item + 0x80, pad);                        // Connected Unit: back to the bunker
    dwwrite(item + 0xDC, dwread(item + 0xDC) | 0x40); // Status Flags: in transport
    bwrite(item + 0x4D, 23);                          // Main Order ID: Nothing 2
    bwrite(item + 0x4E, 0);                           // Main Order State
    return 1;
}
```

### ⑤ Slot color — shows item state as color
A slot's color is that unit's [HP](reference.md#cunit-08) ratio. After changing health, write `1` to [Selection Status Refresh Flag](reference.md#eud-59723c) to redraw the panel at once.

## Caveats
- **The corner bunker's [Units.dat - Transport Space Provided](reference.md#eud-660988) must be `0`.** Without it, the unload searches the bunker's slots, runs past the end and overwrites nearby memory.
- **Keep the ground around the bunker clear and keep enemies away.** Item units need empty ground to be set down on briefly.
- **Check the hero is alive before re-arming.** When the hero dies, the engine also cleans up the units in its slots. Re-arm only while the hero's [Main Order ID](reference.md#cunit-4d) is not `0`.
- **Use separate unit types for the hero, bunker and item units.** Unit data and [Unit Information](reference.md#eud-5193a0) apply to the whole type.
