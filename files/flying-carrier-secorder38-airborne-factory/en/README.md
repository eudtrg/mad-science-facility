# A Carrier That Trains Units in Flight

## What the video shows
The left side is a land drop zone and the right side is deep ocean. Slots 6 to 8 on the Carrier's command card train units, and slot 9 cancels.

- `[J]`: a Carrier flying and fighting with 8 Interceptors trains a Zealot, a Siege Tank with its turret and a Battlecruiser in turn. The status panel shows the stock five-slot icons and progress bar, and each finished unit appears where the Carrier passed. The Battlecruiser comes out over the ocean too.
- `[K]`: cancelling mid-training returns all minerals and gas. A ground unit started over the ocean is fully refunded on completion, even after the Carrier has flown over land.
- `[L]`: a Carrier halfway through a Siege Tank is shot down, and the hidden tank and its turret are cleaned up without a trace.

## Concepts
```
 ① Command card       ── stock train and cancel buttons on the Carrier's card
        │ button click = standard synced train packet
        ▼
 ② Requirements       ── an unused line becomes "current unit is Carrier", trainable units point at it
        │ if it passes: into the build queue, secondary order 38
        ▼
 ③ Non-building production ── Carrier and Reaver families build a hidden child unit even though not buildings
        │ work animations requested during production → missing from the Carrier script
        ▼
 ④ Creation bracket   ── full iscript field at 0 only at creation → requests return early, no rock
        │
        ▼
 ⑤ Start-position rule ── finished units are placed near where training started, refunded if they cannot be
```

### ① Command card — stock train and cancel buttons
→ Concept card: [Command card](concepts/button-set.md)

Point the [s_button Offset](reference.md#eud-5187e8) rows of the Carrier (`72`) and Gantrithor (`82`) at a new button array. A row holds the button count `9`, the array address and `0xFFFF`.
- Build the array, 20 bytes × 9 slots, in an unused spot of global memory (fixed location `0x52F600` in global memory). This spot is used so the Probe's basic build menu array (`0x516D08`) is not overwritten.
- Slots 1 to 5 are the Carrier's usual move, stop, attack, patrol and hold; slots 6 to 8 are stock train buttons (the same visibility condition and action as the SCV and Zealot buttons) for the Zealot, Siege Tank and Battlecruiser; slot 9 is the stock cancel-training button (value `254`). Keep them in ascending slot order.
- Leave out the Carrier's Interceptor build button.
- When done, write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to rebuild the card.

```eps
writeVarButton(BUF_CARRIER_FACTORY + 100, 6, 65,  COND_TRAIN_REQ,    ACT_TRAIN_UNIT,   UID_ZEALOT,        UID_ZEALOT,        600, 0);
writeVarButton(BUF_CARRIER_FACTORY + 120, 7, 5,   COND_TRAIN_REQ,    ACT_TRAIN_UNIT,   UID_TANK,          UID_TANK,          591, 704);
writeVarButton(BUF_CARRIER_FACTORY + 140, 8, 12,  COND_TRAIN_REQ,    ACT_TRAIN_UNIT,   UID_BATTLECRUISER, UID_BATTLECRUISER, 596, 707);
writeVarButton(BUF_CARRIER_FACTORY + 160, 9, 236, COND_CANCEL_QUEUE, ACT_CANCEL_QUEUE, 0,                 254,               693, 0);
bindButtonSet(UID_CARRIER,    9, BUF_CARRIER_FACTORY);
bindButtonSet(UID_GANTRITHOR, 9, BUF_CARRIER_FACTORY);
flushCommandCard();  // Current Button Set = 0xFFFF
```

### ② Requirements — an unused line rewritten for the Carrier
→ Concept card: [Requirement table](concepts/unit-reqs.md)
- Overwrite the unused Lurker (`103`) line in [Unit Reqs data](reference.md#eud-514178), five words from word 171 (fixed location `0x5142CE` in the global table), with `0xFF02 0x0048 0xFF01 0xFF02 0x0052`: "current unit is Carrier, or current unit is Gantrithor". The original `0xFF05` condition drops out, and the end marker `0xFFFF` at word 176 right after stays as is.
- Set [Units.dat - Dat Requirement Offset](reference.md#eud-660a70) of the five trainable types (Zealot `65`, Dragoon `66`, Siege Tank `5`, Corsair `60`, Battlecruiser `12`) to `171` so they point at this line.
- The engine fills this whole offset table the first time it checks a requirement, and that moment can differ between players. So at frame 0, fill all 228 entries with the same values for every player first, then change only the five.

### ③ Non-building production — secondary order 38 turns the Carrier into a factory
→ Concept card: [Build queue](concepts/build-queue.md)
- The standard train packet does not check for a building. As long as the requirement passes, it puts the unit in [Build Queue 1](reference.md#cunit-98) to [Build Queue 5](reference.md#cunit-a0) and turns on [Train (Normal)](reference.md#dat-orders-38) in [Secondary Order ID](reference.md#cunit-a6).
- This secondary order's child creation step lets the Carrier and Reaver families through among non-buildings; this technique uses only the Carrier family. The step creates a hidden child unit and hangs it in [Unit beingBuilt](reference.md#cunit-ec), and for a Siege Tank it creates the turret [Sub Unit](reference.md#cunit-70) as well.
- The Carrier counts as a Protoss unit, so it runs with no Pylon power check. The Carrier's status panel also draws the stock five-slot icons and progress bar whenever its build queue is not empty.
- Every train and cancel is a standard synced packet, so it behaves the same in single player, multiplayer and replays.

### ④ Creation bracket — blocking the missing work animations
→ Concept card: [Images and iscript](concepts/iscript.md)

Secondary order 38 calls work animations (19 and 20) when training starts and ends, but the Carrier script has those slots empty, so left alone a rock appears.
- The step that creates the main image copies the [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) value into a flag inside the unit's image only at the moment of creation.
- So with the Carrier image ([Carrier](reference.md#dat-images-112), `112`) value bracketed, `0` right before creation and `1` right after, that Carrier's work animation requests return early and no rock appears. Init and death animations and flight physics (flingy movement) are unaffected.

```eps
function spawnFactoryCarrier(owner, loc) {
    if (owner >= 8) return 0;
    var prev = bread(IMAGES_USE_FULL_ISCRIPT + IMG_CARRIER);
    var u = dwread(NEXT_UNIT);                           // next unit to be created
    bwrite(IMAGES_USE_FULL_ISCRIPT + IMG_CARRIER, 0);    // 0 right before creation
    CreateUnit(1, UID_CARRIER, loc, owner);
    bwrite(IMAGES_USE_FULL_ISCRIPT + IMG_CARRIER, prev); // restore right after
    if (dwread(NEXT_UNIT) == u) return 0;
    return u;
}
```

### ⑤ Start-position rule — dropped where the Carrier passed
The hidden child's position does not change during training. On completion, the engine looks for a spot only inside a `256×256`-pixel box around where training started.
- Start over land and fly on, and the finished unit lands back at that spot along the path.
- A ground unit started over ocean or space void more than 128 pixels from shore finds no spot even if the Carrier reaches land before it finishes, and is fully refunded automatically. Air units come out over the ocean too.
- On cancel, shoot-down or transfer with `GiveUnits`, the engine also cleans up the hidden child, its turret and supply on its own.

## Caveats
- **Everything changed is shared by all players.** That is the requirement table, the requirement offsets, the Carrier and Gantrithor command card rows, and the full iscript field of the Carrier image. The demo map also shortened [Units.dat - Build Time](reference.md#eud-660428) to fit the recording, but the technique does not need it. Back up the original values and restore them in one go.
- **Carriers preplaced in the map cannot use it.** The full iscript `0` only takes effect at creation. Always create factory Carriers with the bracket above.
- **Do not use it on Reavers (`81`, `83`).** Reavers move and attack through their script, so created inside the `0` bracket they can neither move nor attack. Use only the Carrier (`72`) and Gantrithor (`82`).
- **Do not mix the Interceptor build button into the same card.** The hangar and the build queue clash. Load Interceptors in advance and use a train/cancel-only card.
- **Training units of another race needs that race's supply building.** Siege Tanks and Battlecruisers need Supply Depots; Zealots and Corsairs need Pylons.
