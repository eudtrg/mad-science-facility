# Hallucinations That Fire Real Spells

## What the video shows
- Marines with Acid Spores fire at an Overlord: the real Marine's spores stack, while the hallucinated Marine's are blocked at 0 stacks and 0 damage. After switching the explosion to Broodlings, one shot from the hallucinated Marine kills an Ultralisk and spawns 2 real Broodlings.
- A Dragoon's shot, switched to EMP, hits a target next to two invincible Archons. The invincible real Archon loses only its shields and survives at 10 HP; the invincible hallucinated Archon dies instantly.
- With the Firebat's flame switched to Maelstrom, the real Firebat survives and snares enemies, while the invincible hallucinated Firebat vanishes the moment it fires its first burst.

## Concepts
```
 Bullet fired by a hallucination ── gets a hallucination mark (hitFlags 0x02)
        │
        ▼ on impact, split by explosion type
 ① Where the mark is checked ── only normal damage and Acid Spores (18) → blocked
    the other 14 spell explosions ── never check it → spell takes effect
        │
        ▼ among them
 ② Broodlings (7)            ── never checks whether the shooter is a hallucination → 2 real Broodlings
 ③ EMP (8) / Maelstrom (22)   ── kill hallucinations in range regardless of invincibility
        │
 ④ Safety guards             ── filter crashing explosion IDs, bullet weapons only, unit count guard
```

### ① Where the mark is checked — only two paths block it
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md), [Unit status and advanced flags](concepts/unit-flags.md)

When a hallucination ([Status Flags](reference.md#cunit-dc) `0x40000000`) fires, the bullet's [hitFlags](reference.md#cbullet-62) get the hallucination mark `0x02` right after it is created. But where impacts are dispatched by explosion type, only two paths check that mark and block: normal damage and Acid Spores (`18`, air only).
- The other 14 spell explosions, `4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 21, 22`, never read [hitFlags](reference.md#cbullet-62). Broodlings (`7`), EMP (`8`), Stasis (`12`), Dark Swarm (`13`) and Maelstrom (`22`) are among them.
- So setting a bullet weapon's [Weapons.dat - Effect](reference.md#eud-6566f8) to one of them lets a hallucination's bullet slip past the normal damage block and apply the spell as is. It deals 0 damage and costs no energy.

### ② Broodlings — a hallucinated shooter spawns real units
The Broodling handler checks only whether the target is a hallucination, never the shooter. Switch the Marine weapon (`0`) explosion to `7` and one shot from a hallucinated Marine kills an enemy Ultralisk and spawns 2 real Broodlings, without the hallucination bit, owned by the shooter's player. The same Marine with Acid Spores (`18`) is blocked against air targets at 0 stacks and 0 damage.

### ③ EMP and Maelstrom — kill hallucinations regardless of invincibility
Both explosions run a callback for every unit in their square area, check the hallucination flag (`0x40000000`) first and call the kill function right away.
- **EMP (`8`)**: the area is the square radius in the EMP weapon's (`33`) [Weapons.dat - Splash Inner Radius](reference.md#eud-656888). When killing hallucinations it never checks the invincible flag (`0x04000000`) at all. Switch the Dragoon weapon (`66`) to `8` and hit a decoy target next to them: the invincible real Archon in range loses only its shields and survives at 10 HP, while the invincible hallucinated Archon dies straight through its invincibility.
- **Maelstrom (`22`)**: the area is a `±48`-pixel square. The hallucination kill branch comes before the invincibility check, and even before the comparison that excludes the shooter itself. Switch the Firebat weapon (`25`), whose 32-pixel range keeps it inside its own Maelstrom area, to `22`: the real Firebat survives and snares enemies, while an invincible hallucinated Firebat kills itself on its first burst regardless of invincibility. One melee hit tells real from fake.

### ④ Safety guards — filter crashing IDs and bulletless weapons
Explosion IDs go through a whitelist, the original value is saved on the first change and restored when done. Unit-spawning explosions (`7`, `13`, `17`) are refused once [Unit Pool In-Use Count](reference.md#eud-6283f0) reaches 1,650.

```eps
function isSafeExplosionType(exp) {
    if (exp >= 25 || exp == 19 || exp == 20 || exp == 23) return 0;
    return 1;
}

function setWeaponExplosion(wid, exp) {
    if (hasBulletPath(wid) == 0 || isSafeExplosionType(exp) == 0) return 0;
    if (isSpawnerExplosion(exp) != 0 && countActiveUnits() >= MAX_ACTIVE_UNITS) return 0;
    if (bakExpSaved[wid] == 0) {
        bakExpVal[wid] = bread(WEP_EXPLOSION + wid);   // original Weapons.dat - Effect
        bakExpSaved[wid] = 1;
    }
    bwrite(WEP_EXPLOSION + wid, exp);
    return 1;
}
```

- `hasBulletPath` checks that the weapon's [Weapons.dat - Graphics](reference.md#eud-656ca8) is not `0`. Weapons without a bullet never read the explosion type.
- While firing unit-spawning explosions repeatedly, check the active unit count every tick and restore that weapon's original explosion when it hits 1,650.

## Caveats
- **Unhandled explosion IDs crash.** A bullet whose [Weapons.dat - Effect](reference.md#eud-6566f8) is `19` (Mind Control), `20` (Feedback), `23` or `25` and up closes the game the moment it hits. Always go through the whitelist.
- **Only bullet-spawning weapons are affected.** Explosion dispatch only runs for weapons that create a bullet. Pure melee weapons with [Weapons.dat - Graphics](reference.md#eud-656ca8) `0` (Zealot `64`, Zergling `35`, Ultralisk `40`) deal melee damage directly without a bullet, so changing their explosion type does nothing. For the melee self-kill test, use a melee weapon that does create a bullet, such as the Firebat's (`25`).
- **Purge invincible hallucinations with area explosions only.** Single-target spell explosions (`16` Restoration, `21` Optical Flare) are stopped by the normal attack target filter, so use EMP (`8`) or Maelstrom (`22`). Acid Spores (`18`), used for the blocking comparison, only stack on air units.
- **Weapon tables are shared by the whole map.** [Weapons.dat - Effect](reference.md#eud-6566f8) and EMP's [Weapons.dat - Splash Inner Radius](reference.md#eud-656888) change for that weapon for every player. While changed, every Marine (`0`), Dragoon (`66`), Firebat (`25`) and Science Vessel EMP (`33`) is affected too, so restore the originals afterwards.
- **Keep `coordinate + EMP radius` at 32,767 or less.** Beyond that the signed value flips. Even at the edge of the largest map (8,191), a radius up to 24,576 stays within the limit. Use unit-spawning explosions only while active units are under 1,650.
