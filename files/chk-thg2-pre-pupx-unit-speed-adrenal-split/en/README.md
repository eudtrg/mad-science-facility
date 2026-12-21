# Unupgraded Zerglings Within an Upgraded Player

## What the video shows
The top lane holds a P1 Zergling placed through THG2, the bottom lane a P1 Zergling placed through UNIT. They are the same unit type owned by the same player.

- When each Zergling attacks a Supply Depot, the bottom one hits more often. After burrowing and coming back up, both take a Queen's Ensnare: the top slows from `5.6` to `2.1` and the bottom from `17.0` to `5.6`. When Ensnare wears off, each returns to its own speed.
- `[L]` scene: a bottom Zergling freshly made with `CreateUnit` during the game gets both bits and the fast speed right away (`Bits 0 vs 3`, `Top Speed 5.6 vs 17.0`).

## Concepts
```
 Fixed processing order of the map loader (independent of order in the file)
   … → THG2 → … → PUPx → PTEx → UNIT
         │           │              │
         │           │              └ UNIT Zerglings: read level 1 and get both bits
         │           └ raises P1's Metabolic Boost and Adrenal Glands to level 1
         └ THG2 Zerglings: read level 0 and spawn without both bits
        │
        ▼ during the game
 Speed and attack rate only re-read the bits fixed at creation
 Burrow, Ensnare and transport leave the bits alone; only research completion re-applies them
```

### ① Processing order — THG2 before PUPx, UNIT after
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

Whatever order the sections appear in the file, the map loader creates THG2 units before PUPx upgrades and UNIT units after. This holds for VER 59, 63, 64, 205 and 206 alike. So units meant to stay unupgraded go in THG2, and upgraded ones go in UNIT.
- A THG2 record is 10 bytes: `(unit_id, x, y, owner, unused, flags)`. In a UMS game, a non-building THG2 record takes the normal unit creation path.
- With flags `0x1000` (sprite only), only the graphic remains and no unit is made; with `0x8000` (disabled), the unit is made and then disabled. This map's build tool only allows flags `0`.

### ② Bits fixed at creation — read the upgrade level at the moment of birth
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

At the end of unit creation, the upgrade-apply step reads the owner's Metabolic Boost and Adrenal Glands levels, sets `0x10000000` (movement speed) and `0x20000000` (attack speed) in [Status Flags](reference.md#cunit-dc), and sets [Flingy Top Speed](reference.md#cunit-34).
- When the THG2 Zerglings spawn, PUPx has not been read yet, so both levels are 0. They spawn at base speed without either bit.
- PUPx is 2318 bytes: max level 12×61, start level 12×61, default max 61, default start 61, per-player override 12×61, in that order. For P1's 27 (Metabolic Boost) and 28 (Adrenal Glands), set override `0`, start `1` and max `1`.
- Once PUPx is processed, P1's cells in the per-player global tables [SC Upgrades Researched (0-45)](reference.md#game-e1c0) (current level) and [SC Upgrades Available (0-45)](reference.md#game-df98) (max level) become `1`. The UNIT Zerglings created afterwards read level 1 and get both bits and the higher top speed.
- The demo also locks P1 Ventral Sacs (24) and uses PTEx to give P1 Burrowing and P2 Ensnare as researched. Both are only for the demo.

In game, reading the two bits is enough to confirm the split.

```eps
// 0 = neither, 1 = movement speed only, 2 = attack speed only, 3 = both
function getUpgradeBitPair(u) {
    const flags = dwread(u + 0xDC);             // Status Flags
    var pair = 0;
    if ((flags & 0x10000000) != 0) pair += 1;   // movement speed bit
    if ((flags & 0x20000000) != 0) pair += 2;   // attack speed bit
    return pair;
}
```

### ③ Calculations that only re-read the bits — unchanged through burrow, Ensnare and transport
→ Concept card: [Status timers and disable checks](concepts/status-timers.md), [Flingy](concepts/flingy.md)

Movement speed comes from `(stimmed) + (movement speed bit) − (ensnared)` and attack rate from `(stimmed) + (attack speed bit) − (ensnared)`. Neither looks at the player's upgrade level again.
- For attack rate, a positive sum halves the weapon cooldown (minimum 5 frames), zero keeps it (8 frames for a Zergling), and a negative sum makes it 1.25× (10 frames for a Zergling). The remaining wait goes into [Ground Weapon Cooldown](reference.md#cunit-55).
- Burrowing and unburrowing only toggle the burrow-related bits in [Status Flags](reference.md#cunit-dc).
- Ensnare writes `75` to [Ensnare Timer](reference.md#cunit-116) and recalculates speed, then counts down by 1 every 8 frames and recalculates again at 0 (600 frames). Both times use the formula above, so during Ensnare the unupgraded unit drops below base speed and the upgraded one drops to base speed, and each returns to its own speed when it wears off.
- Loading into and unloading from an Overlord, and `KillUnit`, do not call the upgrade-apply step either.

### ④ Only research completion re-applies — lock start and max level at 1
The moment an upgrade finishes researching, the engine walks all of that player's matching units and sets the bits again. With both start and max level at 1, there is no further level to research, so this path never opens. That keeps the unupgraded Zerglings to the end of the game.

## Caveats
- **Never transfer ownership of the unupgraded units.** `GiveUnits` and Mind Control call the upgrade-apply step again and give both bits to the unupgraded units too. To reposition them, use `MoveUnit`, which does not call that step.
- **Do not leave research levels open.** If the max level is opened to 2 or more and research is allowed, the unupgraded Zerglings get upgraded the moment it completes.
- **Units created during the game get both bits right away.** With the level locked at 1, `CreateUnit` Zerglings spawn upgraded. If you need more unupgraded units, pre-place them in THG2 and bring them out with `MoveUnit`.
- **The demo patch rewrites THG2 and UNIT entirely.** THG2 becomes six P1 Zerglings and UNIT becomes two start locations and four P1 Zerglings, so the original map's placements are lost. For other maps, change it to append the needed records instead.
- **The same method works for the 9 normal units that get the movement speed bit based on research level:** Vulture (Ion Thrusters), Zergling (Metabolic Boost), Hydralisk (Muscular Augments), Ultralisk (Anabolic Synthesis), Overlord (Pneumatized Carapace), Zealot (Leg Enhancements), Shuttle (Gravitic Drive), Scout (Gravitic Thrusters) and Observer (Gravitic Boosters). Only the Zergling (Adrenal Glands) gets the attack speed bit. The Lurker always gets the movement speed bit regardless of research, so it cannot be split.
