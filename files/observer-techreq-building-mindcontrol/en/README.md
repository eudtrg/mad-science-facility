# Observer Mind Control That Steals Buildings

## What the video shows
P1's cloaked Observer targets P2's fortress. The on-screen text shows both Observers' mana (MP) and how many buildings and units have defected.

- The Observer using this technique gains mana while cloaked, while the comparison Observer's mana stays frozen.
- `[J]`: with the Psionic Link off, the Mind Control button is grey and cannot be used. With it on, one `[C]` cast on the enemy Bunker brings over the Bunker and the four Marines inside.
- `[K]`: after mana recharges, casting on the enemy Command Center brings over the attached Comsat Station as well. P2's screen never shows the cloaked Observer.

## Concepts
```
 ① Command card graft      ── Observer (84) button set row ← copy of the Dark Archon (63) row
        │ Feedback, Mind Control and Maelstrom are each checked
        ▼
 ② Misaligned tech req     ── shift tech 27's start by two words so only the "Dark Archon completed count" check remains
        │ the other two spells fail "current unit = Dark Archon" and hide
        ▼
 ③ Psionic Link            ── Dark Archon completed count cell 0/1 → lock/unlock that player's Observer button
 ④ Mana while cloaked      ── spellcaster bit + per-unit cloak mana exemption bit
 ⑤ Building targets        ── the target check reads the global building bit; the chain transfer reads per-unit status and load slots
```

### ① Command card graft — the Dark Archon button set on an Observer
→ Concept card: [Command card](concepts/button-set.md)
In the [s_button Offset](reference.md#eud-5187e8) table, copy the 12 bytes of the Dark Archon (`63`) row into the Observer (`84`) row and write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c).
- The command card checks the Feedback, Mind Control and Maelstrom buttons separately. Once ② lets only Mind Control pass, the Observer's card shows just `[C] Mind Control` and the engine hides the other two on its own.
- The Mind Control order ([Use Ability (Mind Control)](reference.md#dat-orders-182)) does not call the caster's spell animation, so no rock appears on the Observer.

```eps
// Global s_button table: 12 bytes per unit type
function graftButtonSet(dstUid, srcUid) {
    const dst = 0x5187E8 + dstUid * 12;
    const src = 0x5187E8 + srcUid * 12;
    dwwrite(dst, dwread(src));
    dwwrite(dst + 4, dwread(src + 4));
    dwwrite(dst + 8, dwread(src + 8));
    SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF);  // redraw the command card now
    return 1;
}
```

### ② Misaligned tech requirement — keep only Mind Control
→ Concept card: [Requirement table](concepts/unit-reqs.md)
The stock condition for tech 27 (Mind Control) in [Tech Use Req Data](reference.md#eud-514a48) reads `[tech researched check, current unit check, Dark Archon, end]`.
- Shifting cell 27 of [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8) by two words, from `319` to `321`, makes the parser skip the first two commands and read the Dark Archon number (`63`) as a standalone "owns completed unit" check.
- Feedback and Maelstrom keep their stock offsets and still require "current unit is a Dark Archon". So on the Observer only those two buttons hide.
- Fill all 44 cells at the start tick with stock offsets and no `0xFFFF`, with only cell 27 at `321`. Looking up a tech whose offset is `0xFFFF` locally reinitializes the table, which can make clients disagree.

### ③ Psionic Link — toggle the button without any Dark Archon
The misaligned condition looks at that player's completed Dark Archon count. Use the Dark Archon (`63`) / player cell inside the global [Completed Unit Counts Table](reference.md#game-5cf4) as a switch.
- At `1`, the Mind Control button of Observers owned by that player turns on. At `0`, the condition returns `−1`, so the button greys out and casting is blocked. No Dark Archon needs to exist on the map.
- Write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) right after changing it so it shows at once.
- The demo also sets the Mind Control byte of [BW Technologies Researched (24-43)](reference.md#game-10050) to `1`. With offset `321`, though, the research check is skipped, so what actually gates the button and the cast is tech availability ([BW Technologies Available (24-43)](reference.md#game-ff60)) and the Dark Archon completed count.

```eps
// Global Completed Unit Counts table: 12 players × 4 bytes per unit type
function setPsionicLicense(player, enabled) {
    dwwrite(0x584DE4 + (63 * 12 + player) * 4, enabled != 0);  // Dark Archon (63) cell
    SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF);
    return 1;
}
```

### ④ Mana while cloaked — turn on two bits
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
Observers have no energy by default. Turning on the spellcaster bit (`0x00200000`) in the Observer's (`84`) [Units.dat - Advanced Flags](reference.md#eud-664080) lets it enter the per-frame energy regeneration loop.
- Permanent cloak initialization only turns on the cloak bit (`0x100`) in [Status Flags](reference.md#cunit-dc), not the cloak mana exemption bit (`0x800`). So with only the spellcaster bit, the energy loop drops into the cloak branch and always skips the regeneration step.
- Turning on `0x800` in [Status Flags](reference.md#cunit-dc) once per Observer lets mana build up while it stays cloaked. Mana starts at `50` on spawn and climbs to the `150` the cast needs.

```eps
function enableCloakedEnergyRegen(u) {
    if (bread(u + 0x4D) == 0 || dwread(u + 0x08) == 0 || dwread(u + 0x0C) == 0) return 0;
    dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x800);   // Status Flags: cloak mana exemption
    return 1;
}
```

### ⑤ Building targets — lower only the global bit
Mind Control's "cannot target buildings" check reads bit 0 (building) of the global [Units.dat - Advanced Flags](reference.md#eud-664080). After placing the target buildings and loading the Bunker, lowering just that type's bit 0 gets past the target rejection.
- When ownership changes, loaded troops are transferred based on whether the unit can carry them and on its load slots. That is how the four Marines in the Bunker come along.
- Add-ons are transferred after a check of the ground building bit in the unit's own [Status Flags](reference.md#cunit-dc). This bit is set when the building is created, so it stays even after the global bit is lowered, and the Command Center's Comsat Station comes over too.

```eps
function unlockBuildingMindControl(targetUid) {
    const addr = 0x664080 + targetUid * 4;    // global Units.dat - Advanced Flags
    dwwrite(addr, dwread(addr) & 0xFFFFFFFE); // lower only the building bit
    return 1;
}
```

### What goes wrong if a piece is missing
- **Without the button set graft**, the Observer keeps only its stock buttons and cannot open the Mind Control targeting cursor.
- **With cell 27 at the stock `319`**, the "current unit is a Dark Archon" condition rejects the Observer immediately. Changing only cell 27 without filling all 44 can let a reinitialization on a local lookup throw multiplayer checks out of sync.
- **With the Dark Archon completed count at `0`**, the misaligned condition returns `−1`, the button stays grey and casting is blocked.
- **Without the spellcaster bit**, the Observer never enters the energy regeneration loop and its mana is stuck at `50`.
- **Without the unit's `0x800`**, the permanent cloak branch skips regeneration and the mana never rises from its starting value.
- **Without lowering the target's building bit**, the target check rejects it as a building at once, and no transfer or chain defection happens.

## Caveats
- **The tables used apply to the whole type.** The Observer row of [s_button Offset](reference.md#eud-5187e8), [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8) and [Units.dat - Advanced Flags](reference.md#eud-664080) affect all players and the whole unit type. Only the Dark Archon completed count cell is per player, so the switch applies to that player's Observers only.
- **Restore the building bit before creating new buildings.** Creating a building of the same type while the global building bit is lowered leaves the new unit without the ground building state. Restore the bit right before placing new ones, and lower it again once placement and Bunker loading are done.
- **Pick production buildings with care.** If the transferred building is training a unit or upgrading, target buildings that have an idle-return animation (Command Center, Nuclear Silo, Nydus Canal) or the Bunker, which has no production.
- **Fill the 44 offsets all at once at the start tick.** If a tech whose offset is still `0xFFFF` is looked up on someone's screen, the table reinitializes and can lead to a desync.
