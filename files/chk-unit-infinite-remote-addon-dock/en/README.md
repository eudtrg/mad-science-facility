# Remote Add-Ons Linking Opposite Ends of the Map

## What the video shows
- A Factory in the west base and a Machine Shop on an east island, 384 pixels of empty space apart, are docked. With the Factory selected the Siege Tank button is live, and Siege Tanks actually come out.
- The two west Command Centers are given to P2 one at a time with a small location, and the Comsat and Nuclear Silo on the east island each follow their main building to P2. The warhead inside the silo stays P1's. Pressing `[K]` again swaps the owners back.
- The west Factory lifts off and the distant Machine Shop turns neutral. Destroying the east Machine Shop of another pair leaves its west Factory intact, but the Siege Tank button locks at once.

## Concepts
```
 Map file UNIT section
   Main building (serial 1001, partner 1002)  ⇄  Add-on (serial 1002, partner 1001)
        │
        ▼ loader at game start
 ① Link queue          ── landed Terran buildings with a non-zero partner go in
 ② Pairing             ── serials match and it is a stock add-on combo (position, distance, terrain, owner unchecked)
 ③ Docking             ── the add-on completion routine plugs it in and syncs the owner
        │
        ▼ during the game
 ④ Following and breaking ── giving the main building moves the add-on; lift-off, death, MoveUnit or infestation breaks the link
```

### ① Link queue — two records point at each other
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

Write two 36-byte records in the UNIT section as a pair.
- Put the record's own serial at `+0x00` and the partner's serial at `+0x20`. Both sides must name each other.
- Put the add-on link value `0x0400` in the link flags at `+0x0A`. The loader does not read it; it is there to match editors.
- Leave `+0x0C` (valid state flags) and `+0x1A` (state flags) at `0`. With the lift bit `0x0004` in both, the loader lifts the building, and lifted buildings are left out of linking.
- Positions are building center pixels aligned to tiles: `(tx × 32, ty × 32 + 16)` for a `4x3` main building and `(tx × 32, ty × 32)` for a `2x2` add-on.

The loader creates a unit per record, applies its properties, then puts landed Terran buildings in a link queue. The function that queues them returns right away if the partner serial is `0`, so a link written on only one side has no pair and quietly drops out.

### ② Pairing — checks the combo, not the distance
After placing every unit, the loader pairs up queue entries whose partner serials match.
- The add-on bit in [Units.dat - Advanced Flags](reference.md#eud-664080) tells which side is the main building and which is the add-on.
- It only checks that the pair is one of the six stock combos per [Unit Reqs data](reference.md#eud-514178): Command Center with Comsat or Nuclear Silo, Factory with Machine Shop, Starport with Control Tower, Science Facility with Covert Ops or Physics Lab.
- Position, distance, terrain and owner are never checked. Pairs more than 2,000 pixels apart, corner to corner across the map, dock just the same.

### ③ Docking — rides the add-on completion routine
Pairs that pass go to the docking routine used when an add-on finishes building.
- It writes the add-on's address into the main building's [Vulture - Spider Mines](reference.md#cunit-c0) field. On buildings this field points at the docked add-on.
- It sets the add-on's [Player ID](reference.md#cunit-4c) to the main building's owner and plays the docking animation. The add-on owner written in the map file is ignored.
- The add-on stays at its map file position, and the same field on the add-on stays empty. When the engine looks for an add-on's main building, it walks the unit list from the start for a building whose field points at it.

```eps
// Add-on docked to the main building, or 0
function getDockedAddon(parent) {
    if (isAlive(parent) == 0) return 0;
    return dwread(parent + 0xC0);
}

// 1 if the main building holds this add-on and the add-on's field is empty (distance unchecked)
function isRemoteDocked(parent, addon) {
    if (isAlive(addon) == 0) return 0;
    if (getDockedAddon(parent) != addon) return 0;
    if (dwread(addon + 0xC0) != 0) return 0;
    return 1;
}
```

### ④ Following and breaking — the main building decides the add-on's fate
→ Concept card: [Build queue](concepts/build-queue.md)
- With the Machine Shop docked, the Factory queues and builds Siege Tanks as usual. The button stays live even across empty space.
- `GiveUnits` never transfers an add-on on its own. Instead, when it gives away a main building it also gives the add-on in that field to the same owner, again with no distance or location check. A small box around one main building is enough to pull in an add-on on the far side of the map.
- The ownership change path has no step that moves the warhead inside a silo. The warhead the silo's [Resource - Resource Count](reference.md#cunit-d0) field points at stays with the old owner; only the silo and its [Silo - Ready](reference.md#cunit-d4) loaded state go to the new owner.
- When the main building lifts off or dies, when the `MoveUnit` trigger moves it, or when a Command Center is infested, the detach routine clears the field and turns the add-on neutral (P12). When the add-on dies, the engine walks every landed building and clears any field pointing at it. Destroying only the Machine Shop across the void locks the Factory's Siege Tank button.

### Demo staging
The link is built from the map file before the game starts, and the functions that read it only read. To pace the demo, a few units' fields are written separately.
- Lift-off is ordered by putting [Lift Off (Building)](reference.md#dat-orders-72) in [Main Order ID](reference.md#cunit-4d).
- Silo loading starts the stock flow by putting a warhead in [Build Queue 1](reference.md#cunit-98), setting [Secondary Order ID](reference.md#cunit-a6) to [Train (Normal)](reference.md#dat-orders-38) and the current order to [Idle (Nuclear Silo)](reference.md#dat-orders-124).
- The Siege Tank and warhead in production get their [Remaining Build Time](reference.md#cunit-ac) cut to 2 frames, and the tank's [HP Gain](reference.md#cunit-a8) is set so it fills its remaining HP in that time. No global tables are touched.

## Caveats
- **Both records of each pair must point at each other.** If one partner serial is 0, the combo is not one of the stock six, or the main building is placed lifted, the link just drops out with no error.
- **The add-on's owner becomes the main building's, whatever the map file says.** The demo's diagonal Control Tower is written as P2 in the map file but becomes P1's when it docks to the P1 Starport.
- **A broken remote link cannot be rebuilt in game.** When lift-off, `MoveUnit` or infestation breaks the link, the add-on turns neutral (P12). When a lifted main building lands again, only an add-on sitting in the usual add-on spot right next to it docks.
- **Avoid giving away a main building with a loaded remote silo.** The silo and its loaded state go to the new owner, but the warhead stays the old owner's. How nuke launch and supply count behave for the new owner in that state has not been verified.
- **The link itself uses only the map data at game start.** Every player gets the same link from the same map file, so it does not desync in multiplayer. When writing extra fields for staging, do it in triggers that run for every player.
