# Transport slots and subunits

> Three stock links between two units: a transport or Bunker and its passengers, a Tank or Goliath body and its turret, and a Carrier or Reaver and its hangar units.

```
Transport / Bunker                        Passenger
  Loaded Unit Index 1–8  ◀── number ──    Connected Unit ──▶ transport / Bunker
  Transport Space Provided  ≥  sum  ◀──   Transport Space Required
                  ▲ boards with the Move/Enter Transport order

Body (Tank / Goliath)  ◀── Sub Unit ──▶  turret      point at each other
  turret type: Units.dat - Subunit 1

Carrier / Reaver   In Hangar Count (inside) · Out Hangar Count (outside)
                   union fields that mean other things for other types
```

### Loading links
Give the [Move/Enter Transport](../reference.md#dat-orders-92) order with the transport in [Order Target Unit](../reference.md#cunit-5c) and the unit boards. The link is written on both units.
- Passenger: [Connected Unit](../reference.md#cunit-80) points at the transport or Bunker. [Status Flags](../reference.md#cunit-dc) gets `0x40` on either one and also `0x20` when inside a building like a Bunker, so mimicking a Bunker load requires both bits for unloading to work.
- Transport: 8 slots from [Loaded Unit Index 1](../reference.md#cunit-b0) fill with 2-byte numbers naming the passengers. They are not pointers.
- Space: the passengers' [Units.dat - Transport Space Required](../reference.md#eud-664410) must not add up to more than [Units.dat - Transport Space Provided](../reference.md#eud-660988).
- The status panel reads the transport's slots; unloading reads the passenger's Connected Unit, loaded bit and owner. When a transport dies, the engine cleans up its passengers too; when a Bunker dies, the units inside come out, and only those with no room to exit die.

### Body and turret
A unit whose [Units.dat - Subunit 1](../reference.md#eud-6607c0) names a turret type takes two unit slots in a row when created. The body's and turret's [Sub Unit](../reference.md#cunit-70) point at each other.
- Turret types have `0x10` set in [Units.dat - Advanced Flags](../reference.md#eud-664080), so clicks and drags skip them, and selecting one picks the body.
- The turret follows the body. Writing the turret's direction directly gets overwritten by the engine to match the body. Its order is overwritten when the body returns to its default idle order, but with `0x1000` set in Status Flags on both body and turret, the turret's order runs properly.

### Hangar
[Carrier/Reaver - In Hangar Count](../reference.md#cunit-c8) is the number inside and [Carrier/Reaver - Out Hangar Count](../reference.md#cunit-c9) the number outside. Each is 1 byte.
- Launching one makes inside −1 and outside +1; returning does the reverse. Scarabs never return, and outside drops when they explode.
- On the hangar unit's side, [Scarab/Interceptor - In Hangar](../reference.md#cunit-cc) records inside (`0`) or outside (`1`).
- Both counts are union fields. The same spot holds the research or upgrade type for buildings and the harvest target for workers, so for units other than Carriers and Reavers the value is not a hangar count.

## Caveats
- **A loading link is split across two units.** Fix only one side and the status panel and unloading follow different sides. Setting `0x20` without a real load closes the game when the unit fires.
- **A unit with a turret needs two empty unit slots.** With only one, neither the body nor the turret is created.
- **Writing the counts alone creates no hangar units.** Fill them with `ModifyUnitHangarCount`. Writing outside larger than the real number closes the game when that Carrier dies.
- **Do not leave hangar fields holding another type's meaning.** After borrowing a hangar with a temporary type swap, clean up before the original type reads that spot its own way.
