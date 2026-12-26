# One-Shot Archons and Self-Burning Supply Depots

## What the video shows
- Act 1: selecting an Archon with max HP -100 shows `350/350 -100/-100` in the status panel. One Marine shot kills it on the spot with 344 shields left.
- Act 2: two Supply Depots with max HP -1 are created already complete by trigger. Both the normal one on the left and the invincible one on the right catch fire and explode right after they appear.
- Act 3: a normal Archon and an invincible Archon face an enemy Marine. The normal one dies to one shot; the invincible one takes the bullets and lives.

## Concepts
```
 Map file UNIx ── a negative max HP (32-bit 1/256 fixed point)
        │ the loader copies it without checking the sign
        ▼
 Unit created complete ── current HP starts at the same negative value
        │
        ├─▶ ② damage check: shields absorb everything, remaining damage 0, but "0 < negative" is false → dies
        └─▶ ③ Terran building burn: (0 × 100) / (-1) = 0 < 34 → catches fire → HP damage without an invincibility check
```

### ① Negative max HP — UNIx does not care about the sign
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

Max HP in the `UNIx` chunk (4168 bytes) is a 32-bit value in 1/256 units. The loader copies it into [Units.dat - Max HP](reference.md#eud-662350) with no sign check.
- Archon ([Protoss Archon](reference.md#dat-units-68)): set the use-default flag (`0x000 + 68`) to `0`, write `-100 × 256` = `0xFFFF9C00` to the max HP cell `0x0E4 + 4×68`, and `350` to the shield cell `0x474 + 2×68`.
- Supply Depot ([Terran Supply Depot](reference.md#dat-units-109)): set the use-default flag (`0x000 + 109`) to `0` and write `0xFFFFFFFF` (fixed-point `-1`) to the max HP cell `0x0E4 + 4×109`.
- Units that appear already complete, through trigger `CreateUnit` or map-file `UNIT` placement, get the same negative value in their current [HP](reference.md#cunit-08).
- The status panel prints the negative HP as is, and the wireframe and HP bar get a positive index like `(-100 × 9) / (-100) = +9`, so nothing crashes.

### ② Shield pierce — zero remaining damage still kills
Damage is first taken from [Shield Points](reference.md#cunit-60), then the remaining HP damage `rem` is compared with current HP `hp` as signed numbers. If `rem < hp` the unit lives; otherwise it goes straight to the kill step.
- Even when 350 shields absorb all 6 Marine damage and `rem = 0`, `0 < -25600` is false, so it never takes the survive branch.
- So it dies to one shot with 344 shields left. Reading that unit's shields on the tick it dies still gives 344.
- Invincible units are filtered out earlier in the weapon damage step and never reach this path. That is why the invincible Archon in act 3 survives.

### ③ Self-burning Supply Depot — burning ignores invincibility
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Every tick, a Terran building checks `(integer HP × 100) / integer max HP < 34`; if true it catches fire and calls the HP damage function directly. Unlike weapon damage, this path does not check the invincible bit (`0x04000000`) in [Status Flags](reference.md#cunit-dc).
- A Supply Depot with fixed-point max HP `-1` satisfies `(0 × 100) / (-1) = 0 < 34` right after completing, so it catches fire with no enemy attack.
- The burn damage goes through the HP check and it explodes on the first tick. A depot made invincible with `SetInvincibility` explodes the same way.

```eps
const UNIT_MAX_HP_BASE = 0x662350; // Units.dat - Max HP, u32 x 228
const SIGN_BIT = 0x80000000;

function readUnitMaxHpRaw(uid) {
    if (uid >= 228) return 0;
    return dwread(UNIT_MAX_HP_BASE + uid * 4);
}
function isNegativeFixed(rawFixed) {
    if (rawFixed >= SIGN_BIT) return 1;  // sign bit set means negative
    return 0;
}
```

### Checking whether a unit is alive
A unit with negative HP has a non-zero HP cell, so "HP 0 means dead" is not enough. Check together that the pointer is not 0, [Main Order ID](reference.md#cunit-4d) is not 0 (dead), the HP cell is not 0 and the sprite pointer is still there.

## Caveats
- **Block every path that creates the unit incomplete.** Incomplete units from production, construction or `THG2` placement start with a large positive HP such as unsigned `max HP / 10` (for example `429,494,169`). Clicking such a unit makes the HP bar math run outside its table and crashes at once. In `PUNI` (5700 bytes), stop every player from producing or building Archons and Supply Depots, and keep `THG2` free of both. Use only map-file `UNIT` placement or trigger `CreateUnit` complete spawns.
- **Turning off use-default makes every field of that unit come from the chunk.** Fill in shields, armor, build time, cost and name index too. Build time in particular must be `1` or more (Archon `300`, Supply Depot `600`); never 0.
- **How `UNIx` is loaded depends on map revision.** Maps with `VER` 59, 63 or 64 read the classic sections first and apply `UNIx` on top if present; maps with `VER` 205 or 206 require `UNIx`. Every revision reads `PUNI`.
- **The max HP table is shared by every player.** A changed unit type dies to one shot or burns itself no matter who owns it.
