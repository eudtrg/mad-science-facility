# Cast and Buff Gauges on a Hero's Status Panel

## What the video shows
A Marine fights two Zerglings with its status panel open. The on-screen text shows, per step, the current icon and percentage, the refund, and the kill count and hit points.

- During the fight, the panel shows a Stim Packs icon with a filling gauge, then switches straight to a Yamato Gun icon and fills again. After the Zerglings die and the Marine moves, a Psionic Storm icon's gauge drains from 100%.
- With a Maelstrom icon at 55%, left-clicking the icon twice leaves both the gauge and the minerals unchanged (refund 0).
- On release, the panel goes straight back to the normal combat panel with 2 kills and 40/40 hit points.

## Concepts
```
 ① Brief building bit ── set Advanced Flags bit 0 → write shared fields → restore (same tick)
        │  remaining time · tech id (44 = none) · upgrade id (61 = none)
        ▼
 ② Swap panel functions ── Unit Information check fn → per-frame refresh, display fn → building panel
        │  tech ≠ 44 → research layout · upgrade ≠ 61 → upgrade layout
        ▼
 ③ Gauge and icon      ── (total − rem) × 100 / total progress bar + cmdicons.grp icon
 ④ Cancel refused      ── icon click → cancel command → not a building → refused at once
 ⑤ Restoring           ── display fn first, check fn a frame later
```

### ① Brief building bit — puts values into building-only fields
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md) · [Transport slots and subunits](concepts/transport-and-subunits.md)

[Building - Addon Building Type](reference.md#cunit-c4) and [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) are shared fields whose meaning depends on the unit type. On every call, the EUD read/write check looks up the building bit (bit 0) of that unit type's [Units.dat - Advanced Flags](reference.md#eud-664080).
- Writes to that flag take effect before the call returns. Within one trigger tick, set bit 0, write the shared fields and clear it right away: the check passes and the simulation tick never sees a building bit.
- In the Addon Building Type field, the upper 2 bytes hold the remaining time and the lower 2 bytes stay `0`. In the In Hangar Count field, the first byte is the tech id (`44` = none) and the next byte the upgrade id (`61` = none).
- Non-building heroes spawn with both ids at `0`. Before swapping the panel, set them to `44`/`61`, and set [Build Queue 1](reference.md#cunit-98) to `0xE4` (empty queue) and [Build Queue Slot](reference.md#cunit-a4) to `0` so the panel does not fall into the production layout.
- The toggle and field writes run on every client alike.

```eps
function writeHeroGaugeRaw(u, techId, upgId, rem) {
    if (isSafeChannelHero(u) == 0) return 0;
    const fAddr = UNITS_FLAGS + wread(u + 0x64) * 4;  // Advanced Flags of this unit type
    const orig = dwread(fAddr);
    dwwrite(fAddr, orig | 1);                         // building bit on
    dwwrite(u + 0xC4, rem * 65536);                   // remaining time (upper 2 bytes)
    dwwrite(u + 0xC8, techId + upgId * 256);          // tech id + upgrade id
    dwwrite(fAddr, orig);                             // restore in the same tick
    return 1;
}
```

### ② Swap panel functions — draws the hero with the building panel
[Unit Information](reference.md#eud-5193a0) is a global table with one 12-byte row per unit type. Each row holds a check function that decides whether to redraw the status panel and a display function that draws it.
- Swap the check function for the stock one that returns `1` every frame for owned units or replays, so gauge changes are redrawn each frame.
- Swap the display function for the shared building panel function. For a completed, non-transport unit with an empty production queue, it goes to the research layout when the tech id is not `44` and to the upgrade layout when the upgrade id is not `61`.
- Keep the original display function value to restore later. This table is only used for drawing.

### ③ Gauge and icon — borrows unused tech and upgrade slots
The research and upgrade layouts draw a `(total − rem) × 100 / total` progress bar and a `cmdicons.grp` icon (0 to 389).
- The research layout uses an unused tech slot (35 to 43): [Techdata.dat - Time](reference.md#eud-6563d8) as the denominator, [Techdata.dat - Icon](reference.md#eud-656430) as the icon and [Techdata.dat - Label](reference.md#eud-6562a0) as the tooltip.
- The upgrade layout uses an unused upgrade slot (55 to 60): [Upgrades.dat - Time Base](reference.md#eud-655b80), [Upgrades.dat - Icon](reference.md#eud-655ac0) and [Upgrades.dat - Label](reference.md#eud-655a40). Set [Upgrades.dat - Time Factor](reference.md#eud-655940) to `0` so the denominator stays the same whatever the upgrade level.
- Lowering the remaining time over time gives a filling cast bar; raising it gives a draining buff bar. Changing only the icon field swaps the picture at once.

### ④ Cancel refused — clicking the icon does nothing
Left-clicking the gauge icon sends a cancel-research or cancel-upgrade command. Both handlers check the [Units.dat - Advanced Flags](reference.md#eud-664080) building bit first.
- A non-building hero has `0` there, so the command is refused before any state is cleared or resources refunded.
- Cancel is a standard synced command, so every client refuses it the same way.

### ⑤ Restoring — back to the combat panel without touching hit points
The original check function value of normal combat units is registered in the EUD write allow-list under a button tag by mistake, so writing it back does not change the real memory.
- So first restore only the display function to the original combat panel and leave the check function on per-frame refresh. Next frame, the combat panel with kills and attack/armor icons comes right back.
- One or more frames later, switch the check function to another stock check function that is allowed to be written. It matches the normal combat check except for the Archon merge order, and it turns off per-frame refresh.

## Caveats
- **Panel functions apply to the whole unit type.** While active, clicking an enemy or allied unit of the same type also hides its kills and attack/armor icons. Use it on hero-only unit types, and borrow only unused tech (35 to 43) and upgrade (55 to 60) slots.
- **Use only safe unit types.** Carriers and Reavers (72/81/82/83), Interceptors and Scarabs (73/85), workers, buildings, add-ons, lifted buildings, subunits, power-ups, resources and units with transport space ([Units.dat - Transport Space Provided](reference.md#eud-660988) of 1 or more) collide with pointers in the shared fields or take the early transport branch, so leave them out. Safe infantry and mechanical heroes never read the shared fields as pointers, even if they die with the gauge on.
- **Keep the denominator at 1 or more and the percentage within 0 to 100.** A denominator of `0` crashes with a division error. A denominator smaller than the remaining time is computed unsigned, so the progress bar comes out wrong.
- **Set the building bit briefly for reads too.** EUD reads check the building bit as well, so a plain read returns `0` for the shared fields.
- **Tooltips use `stat_txt.tbl` string ids.** Map strings cannot be used. For Terran non-building units, the rank string can partly overlap the `Researching` or `Upgrading` text (Zerg and Protoss non-building units have no rank string).
