# A Carrier That Machine-Guns Scarabs

## What the video shows
- **First part**: a Carrier with 40 Interceptors keeps launching them at enemy air units. The on-screen launch count climbs 6 → 13 → 19.
- **Second part**: a Carrier with 30 Scarabs fires homing Scarabs one after another into a ground army. The enemies thin out as the fired count rises.

## Concepts
```
 ① Requirement table   ── make the hangar cap check (Interceptor 8, Scarab 10) always pass
        │
        ▼
 ② Brief type swap     ── in the same tick, turn the Carrier into a Reaver, load Scarabs, turn it back
        │
        ▼ in combat
 ③ Launch order swap   ── children the Carrier sends out get the Scarab attack order instead of the Interceptor one
        │
        ▼ when the Carrier dies
 ④ Cleanup             ── Interceptors and Scarabs are cleared separately by type
```

### ① Requirement table — lifts the hangar cap
→ Concept card: [Requirement table](concepts/unit-reqs.md)
- `ModifyUnitHangarCount` checks the 8 and 10 caps only through one condition (`0xFF0E`) in the global [Unit Reqs data](reference.md#eud-514178) table. In that table's fixed entries for Interceptor (`73`) and Scarab (`85`), replace it with the always-true `0xFF0B`.
- The hangar count fields [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) and [Out Hangar Count](reference.md#cunit-c9) are one byte, counting 0–255 and wrapping to 0 at 256.

```eps
// Fixed entries in the global Unit Reqs data table (0x514178)
function unlockHangarCaps() {
    wwrite(0x514330, 0xFF0B); // Interceptor (73) cap check (+0x1B8): 0xFF0E -> 0xFF0B
    wwrite(0x51434A, 0xFF0B); // Scarab (85) cap check (+0x1D2): 0xFF0E -> 0xFF0B
}
```

### ② Brief type swap — loads Scarabs into a Carrier
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)
- Set the Carrier's [Unit Type](reference.md#cunit-64) to Reaver (`83`), add 30 of the Reaver's hangar units (Scarabs) with `ModifyUnitHangarCount`, then set it back to Carrier (`72`) in the same tick.
- Reading [First Empty Unit](reference.md#eud-628438) right before creating the Carrier gives that Carrier's address.

```eps
function loadScarabsIntoCarrier(carrier, count, owner, loc) {
    var origUid = wread(carrier + 0x64);
    wwrite(carrier + 0x64, 83);                      // disguise as Reaver (83)
    ModifyUnitHangarCount(count, 1, 83, owner, loc); // loc covers the Carrier
    wwrite(carrier + 0x64, origUid);                 // restore in the same tick
}
```

### ③ Launch order swap — launched children attack as Scarabs
The Carrier's combat order [Attack Unit (Carrier)](reference.md#dat-orders-56) takes one child out of the hangar every 9 frames, with no cap on how many are out, and gives it the Interceptor type's [Units.dat - Attack Unit Order](reference.md#eud-663320).
- Change the Interceptor (`73`) entry from [Move&Attack (Interceptor)](reference.md#dat-orders-64) to [Move&Attack (Scarab)](reference.md#dat-orders-65). Launched Scarabs then make a Scarab attack.

### ④ Cleanup — clean even when mixed
When a Carrier dies, cleanup handles Interceptors and Scarabs separately by type, so a mixed hangar disappears without leftovers.

### Reloading Scarabs
Scarabs do not return like Interceptors; they explode and are gone. The Carrier's build button only makes Interceptors. Watch the remaining count in [Carrier/Reaver - In Hangar Count](reference.md#cunit-c8) and repeat ② when it runs out.

## Caveats
- **[Unit Reqs data](reference.md#eud-514178) and [Units.dat - Attack Unit Order](reference.md#eud-663320) apply to the whole map.** While the Interceptor entry holds the Scarab attack, a normal Interceptor Carrier in combat calls an animation Interceptors lack and leaves a permanent rock on the map. Recall all Interceptors of normal Carriers, keep them 500 pixels away, and set the Interceptor entry back to [Move&Attack (Interceptor)](reference.md#dat-orders-64) before they fight again.
- **Scarabs must reach the target within 90 frames of launch to explode.** Carrier-launched Scarabs move through the air and fly straight to the target without being blocked by units or terrain. If one does not reach the target within 90 frames, it vanishes without dealing damage.
- **Each hangar child takes a unit slot.** It counts toward the map's 1700 units.
