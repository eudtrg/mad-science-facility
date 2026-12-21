# A Satellite Factory Docked Across a Chasm

## What the video shows
- Selecting the P1 Command Center and pressing `[F]` shows the placement ghost as two green footprints with the chasm between them, and a Factory is built on the east island and docks to the Command Center.
- With `[L]`, the Command Center lifts off and the east Factory turns neutral at once.
- P2's flying Command Center lands on the west spot, the Factory across the chasm re-docks as P2's, and a Vulture P2 trains comes out on the isolated east island.

## Concepts
```
   West spot               Chasm       East island
 [ Command Center 4x3 ]  ░ 1 tile ░  [ Factory 4x3 ]
 └──────── add-on offset +160 pixels (4 tiles + 1 tile) ────────┘

 ① Command card button ── puts a Factory add-on button on the Command Center card
 ② Factory as add-on   ── advanced flags · add-on offset · requirements
        │  both footprints are checked on either side of the chasm, both green
        ▼
 ③ Building across     ── stock add-on construction builds and docks it
 ④ Lift-off and 1-pixel bridge ── lift-off makes it neutral; landing reaches it by 1 pixel, re-docks it and changes owner
```

### ① Command card button — a Factory build button on the Command Center
→ Concept card: [Command card](concepts/button-set.md)

Overwrite the 20 bytes at position 7 in the Command Center's button array (the stock Comsat Station button, fixed entry `0x517F88` in the global button array).
- Position `7`, icon and values `113` (Factory), the single-selection unit requirement check as the visibility condition, and the stock add-on build action used by the Comsat and Nuclear Silo buttons. Strings are `654` (Build Factory, hotkey F) and `712`.
- Right after, write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) so the selected card redraws.

```eps
function patchCommandCardButton() {
    dwwrite(BTN_CC_SLOT4 + 0,  7 + UID_FACTORY * 65536);   // position 7, icon 113
    dwwrite(BTN_CC_SLOT4 + 4,  BTN_REQ_SINGLE_UNITREQ);    // visibility condition
    dwwrite(BTN_CC_SLOT4 + 8,  BTN_ACT_BUILD_ADDON);       // stock add-on build action
    dwwrite(BTN_CC_SLOT4 + 12, UID_FACTORY + UID_FACTORY * 65536);
    dwwrite(BTN_CC_SLOT4 + 16, STR_BUILD_FACTORY_ENA + STR_BUILD_FACTORY_DIS * 65536);
    SetMemoryX(CUR_BTNSET, SetTo, 0xFFFF, 0xFFFF);         // redraw the card
}
```

### ② Factory as add-on — three tables must line up
→ Concept card: [Requirement table](concepts/unit-reqs.md)
- **Advanced flags**: set the Factory (`113`) [Units.dat - Advanced Flags](reference.md#eud-664080) to `0xC4000003`. This turns on the add-on bit `0x02` and clears the flying building bit `0x20`, so a docked Factory cannot lift off by itself.
- **Add-on offset**: set the Factory's [Units.dat - Addon Placement](reference.md#eud-6626e0) to `0x000000A0`, i.e. `+160` pixels east: 4 Command Center tiles plus 1 chasm tile, 5 tiles in all.
- **Requirements**: walk [Unit Reqs data](reference.md#eud-514178) from the start to find the stock Factory entry, then replace the three words at `+4`, `+6` and `+8` from that entry's start with `0x006A` (current unit is Command Center), `0xFF0C` (no add-on attached) and `0xFF07` (not training, researching or upgrading). This overwrites the stock SCV and Barracks conditions.

When the target unit has the add-on bit, the add-on build button opens a dual ghost that checks the main footprint and the add-on footprint together. The two footprints sit apart by the add-on offset, so even with an unbuildable chasm in between, the ghost turns green as long as each footprint is on buildable ground.

### ③ Building across — the stock add-on construction flow
The Command Center builds the Factory on the island across through the stock [Place Add-On](reference.md#dat-orders-36) and [Build Add-On](reference.md#dat-orders-37) flow.
- While building, the Command Center's [Unit beingBuilt](reference.md#cunit-ec) points at the Factory under construction.
- When finished, the Factory goes into the Command Center's [Vulture - Spider Mines](reference.md#cunit-c0) field. On buildings this field points at the docked add-on.
- The docked Factory belongs to the Command Center's owner and trains units as usual.

### ④ Lift-off and the 1-pixel bridge — whoever lands takes the Factory
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)
- When the Command Center runs [Lift Off (Building)](reference.md#dat-orders-72), the engine breaks the add-on link and makes the Factory across the chasm neutral (P12).
- [Land (Building)](reference.md#dat-orders-71) searches for neutral add-ons inside a rectangle that extends the main building's outer edges by 32 pixels each way. It compares against the rectangle's right end (main building right + 32 pixels) with a strict less-than (`<`).
- With the Factory's [Units.dat - Unit Dimensions](reference.md#eud-6617c8) left value at the stock `56` or at `64`, the Factory's left edge lands on or outside the rectangle's end and is not found. At `65` it sits exactly 1 pixel inside, while keeping a 31-pixel margin from the Command Center's landing spot.
- The found Factory also passes the requirement's parent check (Command Center `106`), re-docks and becomes the landing Command Center owner's. Whichever player's Command Center lands on the west spot takes the Factory across the chasm and its production with it.

## Caveats
- **All five values are global tables.** They apply to every player and every Factory in the map. SCVs can no longer build Factories normally, Factories cannot lift off by themselves, and the Command Center's Comsat Station button slot becomes the Factory button.
- **Change the collision box left value only while zero Factories are alive.** With existing Factories, the spatial search index goes out of step. Write all five values at map start before any Factory exists.
- **The requirement patch finds the stock Factory entry by its shape.** If the map has already changed that entry, the search fails and both the button and re-docking get refused.
- **Animations and destruction need no extra care.** The Factory and its construction image have add-on build, lift-off and landing animations, so no rock appears. When the Command Center or Factory is destroyed, the engine clears the link fields on both.
- **In multiplayer, write the values from triggers that run for every player.** In a two-window multiplayer test, P2's takeover and Vulture production stayed in sync on both sides.
