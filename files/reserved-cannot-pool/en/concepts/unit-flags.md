# Unit status and advanced flags

> Bits for one unit's current state, and bits for the traits of a whole unit type. The first apply to that one unit; the second to every unit of the type.

```
Units.dat - Advanced Flags   whole type · shared by all players
   │  some bits are copied when a unit is created
   │  building → GroundedBuilding · air → InAir · invincible → Invincible
   ▼
Status Flags                 one unit · the engine sets and clears them in play
   completed · in air · burrowed · loaded · cloaked · no collision · invincible · hallucination …

Live unit = HP ≠ 0 · Sprite ≠ 0 · Main Order ID ≠ 0
```

### Status Flags
[Status Flags](../reference.md#cunit-dc) holds 32 bits in 4 bytes for one unit. Writing it changes only that unit.
- `0x01` completed, `0x04` in air, `0x10` burrowed, `0x20` in a building, `0x40` in a transport or building (units inside a Bunker have both `0x20` and `0x40` set).
- `0x100` and `0x200` form the cloak stage (`0x300` means fully cloaked). A unit with `0x200000` set is left out of collision checks.
- With `0x04000000` invincible, the unit takes no damage and is not a weapon target. `0x40000000` hallucination takes double damage.

### Units.dat - Advanced Flags
[Units.dat - Advanced Flags](../reference.md#eud-664080) is 4 bytes per unit type: `0x01` building, `0x04` air, `0x08` worker, `0x10` subunit, `0x20000000` invincible, and more.
- Some bits are copied into Status Flags once, when a unit is created. Existing units keep that state even if the table changes.
- Other bits are read again in play, such as placement checks and drawing the health bar on selection. Those take effect for the whole type the moment they change.

### Telling live units apart
When walking the unit slots, a live unit has all three fields nonzero.
- [HP](../reference.md#cunit-08): a unit killed in combat has exactly `0` in that frame.
- [Sprite](../reference.md#cunit-0c): empty slots, failed creations and slots waiting to be reclaimed have `0`.
- [Main Order ID](../reference.md#cunit-4d): a unit killed by trigger Kill or Remove gets `0` (Die) with health left.

## Caveats
- **Write Status Flags with a mask.** 32 bits share one field, and the engine flips some of them during cloaking, burrowing and orders.
- **Do not set `0x20` (in a building) without a real load.** The unit reads a missing building when it fires, and the game closes.
- **Advanced Flags are shared by all players.** A unit created with `0x10` set cannot be clicked or drag-selected, and clearing it only takes effect after a re-registration such as unloading or morphing.
- **Writing `0` to HP does not kill the unit.** Deaths does not go up, and the three checks above see it as dead.
