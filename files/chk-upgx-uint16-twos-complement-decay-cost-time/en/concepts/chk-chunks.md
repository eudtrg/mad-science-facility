# CHK chunks and map load order

> The named sections that make up a map's `scenario.chk`. At game start the loader reads them in its own fixed order, not the order they appear in the file, and fills the in-memory tables.

```
scenario.chk = [name 4B][length 4B][data] × section count   (any order in the file)

Lobby          VER · OWNR · SIDE · FORC  → revision · slots · races · forces
Game start     STRx → MTXM → THG2 → MASK → UNIx → UPGx → TECx
                             └ units made here are born at upgrade level 0
               → PUNI → PUPx → PTEx → UNIT
                        │              └ units made here get those levels
                        └ per-player starting levels written
First frame ──▶ by the time triggers first run, every table is filled
```

### Sections and the tables they fill
A section is a 4-byte name, a 4-byte length and its data. The loader copies each section's data into a table in game memory.
- UNIx writes stat tables such as [Weapons.dat - Damage Amount](../reference.md#eud-656eb0); UPGx writes cost tables such as [Upgrades.dat - Mineral Cost Base](../reference.md#eud-655740). Only entries whose use-default flag is 0 are overwritten.
- PUPx fills the allowed levels in [SC Upgrades Available (0-45)](../reference.md#game-df98) and the starting levels in [SC Upgrades Researched (0-45)](../reference.md#game-e1c0) and [BW Upgrades Researched (46-60)](../reference.md#game-1023c).
- MTXM becomes terrain tiles ([Pointer to "MTXM" map tile data](../reference.md#eud-5993c4)), MASK the starting fog ([Fog of War Masks](../reference.md#eud-657aa0)), MRGN the [Location Table](../reference.md#game-eb70), and OWNR and FORC [Player Slot Types](../reference.md#game-c4) and [Player's Force](../reference.md#game-e4c0).
- UNIT and THG2 (sprite placement) create actual units rather than filling a table. Only UNIT's Start Location entries skip unit creation and go into [Start Locations](../reference.md#game-e630).

### Fixed processing order
The loader loops over its handler list on the outside and the file's section list on the inside. So whatever order the file uses, sections are processed in the order shown above, and it is the same for every revision (VER 59, 63, 64, 205, 206).
- When a name repeats, each handler behaves differently. MTXM, MASK and MRGN overwrite from the start, UNIT processes every section in turn, and FORC clears and refills each time.
- Revisions 59, 63 and 64 read the classic sections (UNIS, UPGS, UPGR and so on), then apply the expansion sections on top. 205 and 206 read only the expansion sections.

### Upgrades between THG2 and UNIT
The moment a unit is created, it reads its owner's upgrade levels, sets its movement and attack speed markers in [Status Flags](../reference.md#cunit-dc) and sets its [Flingy Top Speed](../reference.md#cunit-34).
- A unit written in THG2 with flags 0 is born before PUPx and reads level 0. A UNIT unit comes after PUPx and gets the starting level.
- From then on, speed only re-reads those markers. So the same unit type for the same player stays slow on the THG2 side and fast on the UNIT side for the whole game.

### CHK patches with no memory writes
The loader fills the tables before the first frame, so editing the map file's sections alone changes stats, costs, starting upgrades and placement. Triggers never write memory, and even a map with no EUD triggers gets the THG2/UNIT split above.

## Caveats
- **Re-saving in an editor can overwrite or cut non-standard values.** An editor rewrites sections in the shape it knows. Insert duplicate sections, short sections, values under disabled property bits and THG2 unit entries at the last build step, and check the output file again.
- **Edit the expansion sections.** Revisions 205 and 206 read only UNIx, UPGx and PUPx, and all three must exist. Editing only the classic sections has no effect.
- **A wrong fixed length stops the map from opening.** UNIx is 4,168B, UPGx 794B, PUPx 2,318B, MRGN 5,100B (1,280B in revision 59).
- **The THG2 split ends once levels are reapplied.** Research completing and ownership transfer (GiveUnits, Mind Control) reattach the markers. Lock the starting level equal to the max level and never transfer ownership.
