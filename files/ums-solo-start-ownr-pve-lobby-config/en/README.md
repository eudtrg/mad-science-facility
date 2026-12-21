# A Map Lobby You Can Start Alone

## What the video shows
P1's defenders (Marines and a Siege Tank) are on the left, and the hidden P8's spawn point (a beacon) is on the right. The text at the top is P8's slot type (`1`), lobby visibility (`0`) and the number of P8 units created automatically (`0`).

- `[J]`: The hidden P8 creates 4 Zerglings and 2 Hydralisks and hands them to P9, and this wave attacks the defenders.
- `[K]`: A boss wave of 1 Ultralisk and 4 Hydralisks comes out the same way and advances on the defenders.

## Concepts
```
 CHK (already read in the lobby)
   Map A  OWNR = [6,6,6,6,6,6,6,1, 0,0,0,0]   P1–P7 human + P8 hidden computer (01)
          SIDE[7] = 0 / 1 / 2                 fixed race (5, user select, is forbidden)
   Map B  OWNR = [6,6,6,6,6,6,6,6, 5,0,0,0]   P1–P8 human + P9 computer

 ① Lobby slot test   ── only types 6·5·3·4·7 are shown → P8 at 01 drops out of the force list
    Start head count ── counts types 1·2·5 in slots 0–7 → 1 human + P8 = 2, solo start
 ② Race 5 trap       ── a user-select race spawns a town hall + 4 workers even in UMS
 ③ Map B             ── the single-player check scans all 12 bytes and accepts P9; P9–P12 are wiped at load
 ④ Hidden P8 factory ── CreateUnit(P8) → GiveUnits(P9) → attack order
```

### ① The hidden computer slot — invisible in the lobby, counted at start
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)
In multiplayer (Battle.net and LAN), starting alone with all 8 slots human is impossible because of two engine constraints. Instead, as in Map A, set slot 8's `OWNR` to `01` (hidden computer).
- The lobby slot test returns true only for owner types `6`, `5`, `3`, `4` and `7`, and false for `1`. So P8's [Player's Force](reference.md#game-e4c0) visibility cell and force assignment stay empty, and the lobby's Force 1–4 list shows only P1–P7.
- The game start head count adds up every slot in 0–7 whose type is `1`, `2` or `5`. One human (type `2`) plus the hidden computer P8 (type `1`) reach 2, so a solo start opens at once on both Battle.net and LAN.
- In game, confirm it by P8's [Player Type](reference.md#player-08) being `1` in the player table that starts at [Human ID](reference.md#player-00).

### ② A fixed race — user select spawns a base
When a slot's race is `5` (user select), the map loader swaps it for a random race (`0`/`1`/`2`) and automatically creates a town hall and 4 workers, 5 units in all, even in UMS mode. So fix the hidden computer P8's `SIDE[7]` to `0` (Zerg), `1` (Terran) or `2` (Protoss).
- In game, confirm that P8's [Race](reference.md#player-09) is not `5` and that P8's total in [All Unit Counts Table](reference.md#game-3234) is `0`.

```eps
// Map A invariants: hidden computer · fixed race · hidden in lobby · one hidden slot
function auditHiddenP8SoloConfig() {
    if (getPlayerType(7) != 1) return 0;       // Player Type: hidden computer (01)
    if (getPlayerRace(7) == 5) return 0;       // Race: user select spawns units
    if (getLobbySlotVisible(7) != 0) return 0; // Player's Force visibility cell
    if (countHiddenCompSlots() != 1) return 0; // only one OWNR=01 slot
    return 1;
}
```

### ③ 8 humans + a P9 computer — full multiplayer rooms and single-player tests
With `OWNR` set to `[6,6,6,6,6,6,6,6,5,0,0,0]` as in Map B, multiplayer keeps its 2–8 human rooms as is.
- The single-player custom map check scans all 12 bytes of `OWNR`, so it accepts `OWNR[8]=05` as a computer opponent and a 1-player test passes the not-enough-opponents warning.
- At actual game load, the loader clears the owners of slots 8–11 to `0`, so 2–8 player multiplayer and 1-player single-player games both run normally without an instant win or loss.

### ④ The hidden P8 factory — create, hand over, advance
→ Concept card: [Current order](concepts/current-order.md) · [Shared vision, fog and detection](concepts/vision-fog.md)
The hidden P8 has no automatic units, so create units with `CreateUnit(P8)` and immediately hand them over with `GiveUnits(P9)` to use as the PvE side.
- First, in [Player Alliances](reference.md#game-e544), turn on P9's alliance with itself and set P9 and P1–P7 hostile to each other.
- For each created unit, set [Order Target X](reference.md#cunit-58)/[Y](reference.md#cunit-5a) and [Order Target Unit](reference.md#cunit-5c) to the defenders' leader, then set [Main Order State](reference.md#cunit-4e) to `0` and [Main Order ID](reference.md#cunit-4d) to [Attack Unit (Normal)](reference.md#dat-orders-10) so it advances at once.

```eps
// Create with the hidden P8 and hand to P9 (u is the slot the new unit goes into)
    const u = dwread(0x628438);          // First Empty Unit: slot the next creation uses
    CreateUnit(1, uid, spawnLoc, P8);
    if (dwread(0x628438) == u) return 0; // creation failed
    GiveUnits(1, uid, P8, spawnLoc, P9);
```

## Caveats
- **Never set the hidden computer slot's `SIDE` to `5` (user select).** A town hall and 4 workers are created automatically even in UMS.
- **Use only one `OWNR=01` slot in the whole map.** Two or more can underflow the human head count.
- **P8 belongs to none of Force 1–4.** Target it in triggers with the `P8` slot or `AllPlayers` instead of a Force, and turn off the random start location bit in the `FORC` flags. [Player Alliances](reference.md#game-e544) is a global alliance table, so a change applies to every unit of that player pair.
- **A multiplayer solo start with all 8 slots human is not possible.** The multiplayer loader force-clears P9–P12 and the start check only loops over slots 0–7. Observer slots, replays and protection against automatic victory when players leave all remain safe with Map A.
