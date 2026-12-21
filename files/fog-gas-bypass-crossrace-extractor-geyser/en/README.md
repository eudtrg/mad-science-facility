# Extractors Built on Rock and Command Centers

## What the video shows
On the left is unbuildable rock, on the right an allied Command Center. Neither has a Vespene Geyser nearby.

- `[J]` Lowering only the SCV's sight fails with "You can't build there". Lowering the sight of every allied unit for one frame lets an SCV start an Extractor on the rock and in the middle of the Command Center, and other SCVs join in to finish it.
- `[K]` A freshly completed Extractor has 0 gas. After injecting 5000, SCVs at the Extractor stacked on the Command Center bring back 8 at a time with no travel distance, and gas climbs.
- `[L]` Destroying the Extractor on the rock leaves a neutral Vespene Geyser on the spot with its 5000 gas intact.

## Concepts
```
 Frame T (trigger)
   ② Vision pulse: Sight Range = 12 for the unit types of this player and players sharing vision with it
                   Fog of War Update Counter = 1
   ③ SCV: Build (SCV) state 1, building = Extractor (149), target = 4×2 center
        │
        ▼ very start of frame T+1 (before unit orders)
   Fog recalculation ── keeps explored bits, clears only current vision
   Vision reveal     ── skips sight 12 and above → target 4×2 = "explored + currently fogged"
        │
        ▼
 ① Gas-building check ── explored + fogged → skips the geyser search and allows it
 ③ Not a Refinery     ── creates a new building right at the target center and finishes it Terran-style
        │   (the trigger restores Sight Range at the very start of T+1 · counter = 1)
        ▼
 ④ Completed Extractor has 0 gas ── write Resource Count for +8 harvesting · destroy it for a neutral geyser
```

### ① The gas-building check — ground that was explored but is not visible now
When the building placement check meets a gas building (Refinery `110`, Extractor `149`, Assimilator `157`), it skips Protoss power, terrain/unbuildable/creep and existing building/unit occupancy checks, and goes straight to a gas-only check.
- During a human player's actual construction check, if all target 4×2 tiles are explored but currently covered by fog, the gas-only check skips the geyser search and allows it.
- So all that is left is to hand the target tiles to the SCV's construction check in the "explored + currently fogged" state. Use only SCVs of P1–P8 in a human slot ([Player Type](reference.md#player-08) `2`).

### ② One-frame vision pulse — fog over just the target tiles
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

Writing `1` to [Fog of War Update Counter](reference.md#eud-51ce98) makes the fog recalculation at the very start of the next frame keep explored bits and turn current vision back to fog. Right after that, vision reveal runs before unit orders.
- Vision reveal treats a sight value of `12` or more as out of table range and skips it without stopping. So lowering [Units.dat - Sight Range](reference.md#eud-663238) to `12` for one frame for every unit type lighting the target passes the target 4×2 tiles to the SCV construction check exactly as "explored + currently fogged".
- The types come from the active unit list: the SCV owner's units and units of players who give vision to that owner through [Shared Vision (target-index / trigger-owner bits)](reference.md#game-fc). Up to 32 distinct types in total are registered, including the SCV and Extractor types.
- At the very start of the next frame `T+1`, restore all backed-up sight values and write `1` to the counter again to bring vision back at once.

```eps
var u = dwread(0x628430);                       // start of the active unit list
while (u != 0) {
    const uOwner = bread(u + 0x4C);
    if (uOwner == owner || (dwread(0x57F1EC + uOwner * 4) & ownerBit) != 0)
        _disableSightForUid(wread(u + 0x64));   // save the original, then Sight Range = 12
    u = dwread(u + 0x04);
}
_disableSightForUid(7); _disableSightForUid(149); // SCV, Extractor
dwwrite(0x51CE98, 1);                           // fog recalculation at the start of next frame
_issueScvExtractorOrder(scv, targetX, targetY);
```

### ③ Placing the Extractor directly — give the SCV its build order by hand
→ Concept card: [Current order](concepts/current-order.md), [Build queue](concepts/build-queue.md)

Set the SCV's [Target Pos X](reference.md#cunit-10) and [Target Pos Y](reference.md#cunit-12) to its current position, so state 1 of [Build (SCV)](reference.md#dat-orders-30) treats it as arrived and runs the construction check right away.
- Set [Build Queue Slot](reference.md#cunit-a4) to `0` and [Build Queue 1](reference.md#cunit-98) to `149`, write the 4×2 center to [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), `0` to [Order Target Unit](reference.md#cunit-5c), `1` to [Main Order State](reference.md#cunit-4e) and `0` to [Order Queue Timer](reference.md#cunit-85), then set [Main Order ID](reference.md#cunit-4d) to `30`.
- The SCV build order only searches for and converts an existing geyser for a Refinery (`110`). Any other building, such as the Extractor (`149`), is created right at the target center with no collision push and finished the Terran way ([Building Is Constructed (Terran)](reference.md#dat-orders-44) and the SCV's [Is Building (SCV)](reference.md#dat-orders-33)).
- Other SCVs can help weld by putting the unfinished Extractor into [Order Target Unit](reference.md#cunit-5c) and using [Is Building (SCV)](reference.md#dat-orders-33) state `7`.

### ④ Injecting gas and the neutral geyser — after completion
A newly built Extractor has `0` gas. Writing an amount to [Resource - Resource Count](reference.md#cunit-d0) after completion opens normal `+8` harvesting.
- To send an SCV to harvest, point the target position and [Order Target Unit](reference.md#cunit-5c) at the Extractor and give it [Move to Harvest Gas](reference.md#dat-orders-81). It then continues the stock way through [Can Enter Gas Mine](reference.md#dat-orders-82), [Enter/Exit Gas Mine](reference.md#dat-orders-83) and [Return Gas](reference.md#dat-orders-84). With an Extractor stacked on a Command Center, the trip distance is 0, so it repeats very fast.
- Destroying a completed Extractor makes the engine turn that same unit into a P12 neutral [Vespene Geyser](reference.md#dat-units-188) on the spot, keeping its [Resource - Resource Count](reference.md#cunit-d0) value.

## Caveats
- **The sight table and fog counter are shared by all players.** During the pulse frame, the changed unit types lose their vision for every player. Run it on every client in the same frame, and always restore it as soon as frame `T+1` begins.
- **Every unit lighting the target must drop to sight 12.** If even one of the 4×2 tiles is still lit by another allied or shared-vision unit, the check falls back to the geyser search and construction fails. The pulse can register up to 32 types.
- **Keep units that ignore Sight Range out of the pulse area.** Unfinished ground buildings (fixed sight 4), units blinded by Optical Flare (fixed sight 2), and Ghosts, Overlords, Scouts and Observers with their sight upgrade done (fixed sight 11) keep their vision even when the table changes.
- **Use only the Extractor (`149`).** The Assimilator (`157`) has an empty construction animation, so its sprite can freeze like a rock or the game can crash.
- **Placement and cost conditions apply.** The target 4×2 tiles must already be explored in the previous frame, and the SCV must be within 128 pixels of the target center. The top-left tile of the 4×2 must be in the same walkable region as the SCV, so unbuildable rock, bridges and the inside of a Command Center work, but water and cliffs do not. Starting construction costs 50 minerals.
- **Do not remove a geyser stacked on a Command Center.** Removing it with `RemoveUnit` while the Command Center is alive can also clear the tile occupancy bits under the Command Center. Leave it, or remove the Command Center first before cleaning up.
