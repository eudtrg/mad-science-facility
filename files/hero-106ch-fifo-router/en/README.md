# A Hero Skill Queue That Never Interrupts Movement

## What the video shows
The Marine hero's command card has Move, Stop and Attack plus five skill buttons.

- `[J]`: pressing skills in a row while walking back and forth and fighting an Ultralisk never stops the movement or the attack. Each skill sets off a different explosion.
- `[K]`: pressing skills during cooldown fills the on-screen queue (Queue) up to 5/5, and when the cooldown ends they fire one after another in the order pressed.

## Concepts
```
 ① Skill buttons      ── put stock production buttons on the hero's command card, one channel number each
        │ pressing one sends the synced command {0x1F, channel}
        ▼
 ② Train command      ── takes channels 0–105 without a building check and puts them in the hero's 5-slot build queue
        │ only the secondary order switches to training; the main order stays
        ▼
 ③ Channel setup      ── set cost, availability table and requirements for each channel
 ④ No-op train tick   ── a hero with the Zerg bit keeps its sprite intact when the queue empties
        │
        ▼
 ⑤ Popping inputs     ── when the cooldown ends, pop the front channel and cast it; buttons hide when all 5 slots are full
```

### ① Skill buttons — stock production buttons on a hero
→ Concept card: [Command card](concepts/button-set.md)
A button is 20 bytes: position, icon, condition function, action function, two variables and a description string. Skill buttons reuse the condition and action functions of a stock production building's train button, and both variables (condition and action) hold the channel number.
- Hook that button array to the hero type's row of [s_button Offset](reference.md#eud-5187e8) (12 bytes: button count, array address, `0xFFFF`).
- Right after installing it, and right after a full queue frees up, write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) so the command card redraws at once.
- Basic buttons such as Move, Stop and Attack sit in the same array with their stock condition and action functions.

### ② Train command — 106 channels into a 5-slot queue
→ Concept card: [Build queue](concepts/build-queue.md)
The train button's action puts the 3-byte synced command `{0x1F, channel (2 bytes)}` into the command queue without checking for a building or resources. Its handler only checks for a single selection and the unit requirements, never whether the unit is a building, and accepts channel values from `0` to `105`.
- The enqueue function it calls walks five slots ([Build Queue 1](reference.md#cunit-98) to [Build Queue 5](reference.md#cunit-a0)) starting from [Build Queue Slot](reference.md#cunit-a4) and writes the channel number into the first empty one (`0xE4`).
- It then changes only [Secondary Order ID](reference.md#cunit-a6) to `38` ([Train (Normal)](reference.md#dat-orders-38)). [Main Order ID](reference.md#cunit-4d), the move target and the weapon cooldown are untouched, so walking or shooting carries on.
- Since it is a synced command, every player gets the same channels in the same order.

### ③ Channel setup — cost, availability table and requirements
→ Concept card: [Requirement table](concepts/unit-reqs.md)
A channel number is a unit type number, so that type's production data is used for the checks.
- Cost: with [Units.dat - Mineral Cost](reference.md#eud-663888) and [Units.dat - Gas Cost](reference.md#eud-65fd00) at `0` it is free. Positive values are checked and deducted by the engine itself. With [Units.dat - Supply Used](reference.md#eud-663ce8) at `0` the supply check is skipped too.
- Availability: set the player/channel cell of the global [Player Units available](reference.md#game-18c) table (228 cells per player) to `1`. Hero and special numbers that are off by default (`100`, `105` and so on) do not pass without it.
- Requirements: put a single `0xFFFF` terminator at word index `0x220` of [Unit Reqs data](reference.md#eud-514178) and point the channel's [Units.dat - Dat Requirement Offset](reference.md#eud-660a70) at `0x220`. The requirement list is empty, so it always passes.

```eps
function configureChannel(p, ch, minCost, gasCost, supply) {
    wwrite(0x663888 + ch * 2, minCost);   // Units.dat - Mineral Cost
    wwrite(0x65FD00 + ch * 2, gasCost);   // Units.dat - Gas Cost
    bwrite(0x663CE8 + ch, supply);        // Units.dat - Supply Used
    bwrite(0x57F27C + p * 228 + ch, 1);   // global Player Units available table
    wwrite(0x660A70 + ch * 2, 0x220);     // link to the empty requirement terminator
}
```

### ④ No-op train tick — one Zerg bit prevents sprite corruption
Production for the secondary order [Train (Normal)](reference.md#dat-orders-38) starts only on landed buildings, Carriers, Reavers and Eggs. Putting numbers into a hero's queue spawns no unit, spends no resources or supply, and leaves [Unit beingBuilt](reference.md#cunit-ec) at `0`.
- Turning on bit 0 (Zerg) of the hero type's [Units.dat - Group Flags](reference.md#eud-6637a0) blocks animation 20 when the queue empties.
- Without this bit, units such as the Zealot get a corrupted sprite and spawn a rock when the queue empties.
- The non-building combat status panel does not read the build queue, so no progress bar flickers at the bottom.

```eps
function enableNoOpTrain(heroType) {
    if (heroType >= 228 || heroType == 130) return 0;  // Infested Command Center excluded
    bwrite(0x6637A0 + heroType, bread(0x6637A0 + heroType) | 0x01); // Group Flags Zerg bit
    return 1;
}
```

### ⑤ Popping inputs — up to five stack during cooldown
Left un-emptied, the queue holds up to five inputs in order. The trigger pops the front slot only when the cooldown is `0` and runs that channel's skill.
- Popping shifts the remaining slots forward by one, sets the last slot to `0xE4` and [Build Queue Slot](reference.md#cunit-a4) to `0`.
- Once the queue is empty, [Secondary Order ID](reference.md#cunit-a6) goes back to `23` ([Nothing 2 (Normal)](reference.md#dat-orders-23)).
- The train button's condition function also checks whether the fifth slot is free. With all five slots full the skill buttons hide on their own, so a sixth input is not lost, and redrawing the command card right after a pop brings them back.

```eps
function popFrontChannel(u, idleSecOrder) {
    const ch = wread(u + 0x98);                 // front slot
    if (ch == 0xE4) return 0xE4;
    const wasFull = wread(u + 0xA0) != 0xE4;
    wwrite(u + 0x98, wread(u + 0x9A)); wwrite(u + 0x9A, wread(u + 0x9C));
    wwrite(u + 0x9C, wread(u + 0x9E)); wwrite(u + 0x9E, wread(u + 0xA0));
    wwrite(u + 0xA0, 0xE4); bwrite(u + 0xA4, 0);
    if (wread(u + 0x98) == 0xE4 && bread(u + 0xA6) == 38) bwrite(u + 0xA6, idleSecOrder);
    if (wasFull) SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF); // show the hidden buttons again
    return ch;
}
```

## Caveats
- **Every table used is global.** The Zerg bit, the cost, supply and requirement index of each channel number, [Unit Reqs data](reference.md#eud-514178), [s_button Offset](reference.md#eud-5187e8) and the button array are shared by all players. They apply to the whole hero type and to any normal production building that trains the same channel number.
- **A hero with the Zerg bit counts as Zerg.** Death and supply race tallies and some tooltip icons treat it as Zerg. Zerg HP regeneration checks a different flag, so no HP regenerates. Do not use the Infested Command Center (`130`); it goes into real production regardless of the Zerg bit.
- **Clean up `0xFFFF` in the requirement index.** If [Units.dat - Dat Requirement Offset](reference.md#eud-660a70) still holds `0xFFFF`, the requirement checker re-parses the requirement table from the start and overwrites it. In maps that also use normal production buildings, set up the channel cells after that first init, or clear leftover `0xFFFF` values to `0` beforehand.
- **Heroes with their own secondary order need a different idle order.** A hero that uses a secondary order such as [Cloak](reference.md#dat-orders-109) should go back to that order number instead of `23` when the queue empties.
- **Test positive costs separately.** With positive mineral or gas costs the engine deducts them itself, but combining that with multi-page button switching is not covered by the demo.
