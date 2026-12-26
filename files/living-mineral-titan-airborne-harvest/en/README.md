# A Walking Mineral Titan Mined by Battlecruisers

## What the video shows
The Firebat-shaped mineral titan is at the top, two Battlecruisers are over the band of terrain in the middle, and the Shuttle depot is at the bottom. The on-screen text is the titan's remaining armor (Armor) and the minerals collected (Minerals).

- The titan breathes fire on a nearby Marine and kills it.
- The Battlecruisers fly straight over the terrain band, mine the titan with a beam, and come back to the Shuttle with a mineral chunk on the hull. Each trip takes 8 armor off and adds 8 minerals.
- When the Shuttle depot flies to another spot (`[K]`), the Battlecruisers head for its new position from the next return on.

## Concepts
```
 ① Mineral titan       ── turn the mineral field type into an invincible unit that walks and attacks
        │
        ▼ once, right after creation
 ② Stage animation lock ── pre-set the stage number in the resource field so mining sends no animation requests
        │                   mined 8 at a time, at 0 the engine kills it regardless of invincibility
        ▼ when a Battlecruiser mines
 ③ Air worker          ── worker flag, harvest right-click and the Probe script give beam mining and carrying
        │
        ▼ on the way back with minerals
 ④ Finding a depot     ── the Shuttle passes the completed-count gate and the depot conditions
        │
        ▼
 ⑤ A moving depot      ── unlock the move and patrol requirements, fill the building cleanup fields with empty values
```

### ① Mineral titan — a mineral field that walks and breathes fire
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Change the mineral field's (`176`) Units.dat values so it moves and fights like a Firebat.
- Set [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) to `73` (Firebat). Left as a mineral, its turn radius is 0 and movement math breaks.
- Set [Units.dat - Advanced Flags](reference.md#eud-664080) to `0x3C002000`: the building bit (`0x1`) is off, and only the resource container, invincible and auto-attack traits remain. With the building bit off it is no longer a grounded building, so it walks and attacks.
- Set the three idle order fields [Units.dat - Human Init Action](reference.md#eud-662268), [Computer Init Action](reference.md#eud-662ea0) and [Units.dat - Idle Order](reference.md#eud-664898) to `2` ([Guard (Normal)](reference.md#dat-orders-2)), [Units.dat - Attack Unit Order](reference.md#eud-663320) to `10` ([Attack Unit (Normal)](reference.md#dat-orders-10)), [Units.dat - Ground Weapon](reference.md#eud-6636b8) to `25` (Flame Thrower) and [Units.dat - Seek Range](reference.md#eud-662db8) to `8`. It seeks out nearby ground units, burns them, and returns to idle after the fight.
- Being invincible, no weapon lowers its HP. The only way to bring it down is to mine its armor away.

### ② Stage animation lock — keeps rocks from appearing while it is mined
→ Concept card: [Images and iscript](concepts/iscript.md)

Each mining trip, the engine takes `8` off [Resource - Resource Count](reference.md#cunit-d0), and when it hits `0` it kills the unit at once ([Die](reference.md#dat-orders-0)), invincible or not. Otherwise it picks a mineral stage animation from the remaining amount and plays it only if it differs from the one stored in [Resource - Resource IScript](reference.md#cunit-d2).
- Below `250` remaining, the picked number is always `0x0D`. Keep the armor a multiple of `8` at `248` or less and set the stored number to `0x0D` from the start, and mining never sends a stage animation request.
- Without the lock, each stage change requests animations `13`, `14` and `15`, which the Firebat script does not have. `13` and `15` execute bytes outside the script and create a rock (the rock-shaped error sprite); `14` points past the end of the script file.

```eps
// Right after creation, write one titan's armor and the stage lock (0x0D) together
function armMineralTitan(titan, amount) {
    if (amount < 8 || amount > 248 || amount % 8 != 0) return 0;
    if (wread(titan + 0x64) != TITAN_UID) return 0;
    dwwrite(titan + 0xD0, amount + LOCK_ANIM_0D * 65536);
    return 1;
}
```

One request comes before the lock, at creation. Creating a unit with the mineral field type makes the engine put `1500` in the resource count and request stage animation `20` once, on the spot.
- So when choosing the look, what sits in that script's slot `20` matters. In the Firebat script it is a plain idle loop, so the first frame stays and the normal flow resumes with the next move or attack.
- If the slot is empty, as with the Ultralisk, it executes outside the script, a rock appears over its head, and the frame number goes past the graphic. The graphic box is then empty, so right-click and the harvest button cannot target the titan and fall back to a ground-click move.
- Among stock units with walking and ground attack animations, only the Firebat has an idle loop in this slot. When switching to another flingy, first check that its script takes this request harmlessly.

### ③ Air worker — Battlecruisers mine with a beam and carry the load
Once the Battlecruiser (`12`) is a worker, one right-click runs the stock mining flow [Move to Harvest](reference.md#dat-orders-79) → [Move to Harvest Minerals](reference.md#dat-orders-85) → [Harvesting Minerals](reference.md#dat-orders-87) → [Return Minerals](reference.md#dat-orders-90) unchanged.
- Add the worker bit `0x8` to [Units.dat - Advanced Flags](reference.md#eud-664080) and set [Units.dat - Right-click Action](reference.md#eud-662098) to `4` (harvest). Without the worker bit, the harvest command itself is refused.
- Change the Battlecruiser image's (`218`) [Images.dat - Iscript ID](reference.md#eud-66ec48) to `156` (the Probe script). The Probe script uses only a single 17-direction frame and has the mining beam animation, so it matches the Battlecruiser graphic's frame count. Without it there is no mining animation and the unit stalls.
- Set [Units.dat - Air Weapon](reference.md#eud-6616e0) to `130` (none). Left in place, it requests an air attack animation the Probe script does not have.
- Point the Battlecruiser slot of [s_button Offset](reference.md#eud-5187e8) at the Probe's 5-button array (move, stop, attack, gather, return cargo) and write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to rebuild the command card at once.
- When a worker picks up minerals, the engine reads the main image's special overlay coordinate table without checking. The Battlecruiser image is one of the few combat images that has this table in stock data, so the mineral chunk sits correctly on the hull.

### ④ Finding a depot — the Shuttle passes two gates
To find a depot for the return, the engine goes through two steps.
- First gate: it looks at that player's completed counts of Command Centers, Nexuses, Hatcheries, Lairs and Hives, and does not search at all if they are all `0`. With no fixed base, write `1` to the Command Center (`106`) / P1 cell (`0x5861C4`), a fixed cell inside [Completed Unit Counts Table](reference.md#game-5cf4), only when it is `0`, to open the gate.
- Second gate: among units that are completed, grounded buildings, flagged as resource depots and owned by the same player, it picks the nearest. Air workers skip the terrain connectivity check, so a Shuttle across the terrain band still qualifies.
- Add the resource depot bit `0x1000` to the Shuttle's (`69`) [Units.dat - Advanced Flags](reference.md#eud-664080), and turn on the grounded building bit `0x2` in one Shuttle's [Status Flags](reference.md#cunit-dc). It keeps flying with that bit on alongside the in-air bit `0x4`.
- The nearest depot is searched anew each time, so moving the Shuttle changes where the next return goes. If the flag, the status bit or the completed count is missing, the Battlecruisers stop with minerals still loaded.

### ⑤ A moving depot — allow movement and empty the building cleanup fields
→ Concept card: [Requirement table](concepts/unit-reqs.md)

The stock move order (`6`) and [Patrol (Normal)](reference.md#dat-orders-152) requirements include a `0xFF14` check that refuses grounded buildings.
- Scan [Order Req Data](reference.md#eud-514cf8) for the two entries starting with `[0xFFFF, order number, 0xFF14]` and change that one `0xFF14` word to always-pass (`0xFF1E`). The position is found in the table rather than hard-coded. The depot Shuttle then moves with the `M` and `P` hotkeys.

When a grounded building is removed or destroyed, the engine's building cleanup reads its build queue, addon and research/upgrade fields. Fill these with empty values right after creating the Shuttle.
- Write `0xE4` (no unit) to the five slots from [Build Queue 1](reference.md#cunit-98) to [Build Queue 5](reference.md#cunit-a0).
- Write `0` to the addon slot at [Vulture - Spider Mines](reference.md#cunit-c0), `0x2C` (no tech) to the research slot at [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) and `0x3D` (no upgrade) to the upgrade slot at [Carrier/Reaver - Out Hangar Count](reference.md#cunit-c9).
- These last three are shared fields whose meaning depends on the unit type, and a write lands as the building field only while that type has the building bit (`0x1`) on. So turn the Shuttle's building bit on briefly within the same tick, write, and restore it right away. `RemoveUnit`, `KillUnit` and combat destruction then all clean up without crashing.

```eps
// Make one Shuttle a return depot: fill cleanup fields with empty values, set the grounded building bit
dwwrite(depot + 0x98, 0x00E400E4);
dwwrite(depot + 0x9C, 0x00E400E4);
wwrite(depot + 0xA0,  0x00E4);
const savedFlags = dwread(UNITS_FLAGS + DEPOT_UID * 4);
dwwrite(UNITS_FLAGS + DEPOT_UID * 4, savedFlags | 1);  // building bit only within this tick
dwwrite(depot + 0xC0, 0);
bwrite(depot + 0xC8,  0x2C);
bwrite(depot + 0xC9,  0x3D);
dwwrite(UNITS_FLAGS + DEPOT_UID * 4, savedFlags);
dwwrite(depot + 0xDC, dwread(depot + 0xDC) | ST_GROUNDED);
```

## Caveats
- **The changed Units.dat and image values apply to the whole type and every player.** Write them once at map start while no mineral fields, Battlecruisers or Shuttles exist, and write the titan's and depot's per-unit fields once right after creating them. Every mineral field on the map becomes a titan, and every Battlecruiser becomes a worker with the Probe's 5 buttons and no patrol, hold position or Yamato. Every player's Shuttles qualify as depots, but only those with the status bit set are actual return targets. Hero Battlecruisers (`27`, `28`, `29`, `102`) share the Battlecruiser image and keep their air weapons, so they can request a missing animation in air combat; keep them off the same map.
- **The requirement and completed-count changes are map-wide too.** Move and patrol lose their grounded-building and immobile-type refusals for every unit. Stock units with those two buttons pass both checks anyway, so normal play is unchanged, but a move ordered by trigger or direct order to a unit that cannot move is no longer refused. P1's Command Center completed count reads as `1`, which affects requirements and trigger conditions that read it, and on maps where real Command Centers are built and destroyed this value mixes with the engine's own increments.
- **Use only armor values that are multiples of `8` from `8` to `248`.** Other values break the stage lock or leave a last mining trip that does not divide evenly.
- **Do not stack a small unit on the titan's spot.** Among candidates under the cursor, a unit on a higher layer wins the right-click target if its placement box is smaller, even when the click misses its actual graphic. A small air-height unit such as a map revealer on the titan's spot turns the Battlecruiser right-click into following the revealer, and mining never starts.
- **Multiplayer maps can desync.** The Shuttle depot is a grounded building, so when a depot another player was watching enters fog, a building-style fog ghost stays on that player's screen only, and the random command in the Shuttle script's start animation advances the shared random on that PC only, which can desync the game. In multiplayer maps, change the Shuttle image's (`118`) [Images.dat - Iscript ID](reference.md#eud-66ec48) to one without a random command, or use a unit whose start animation has no random command as the depot.
