# Shots That Pierce Dark Swarm and Burst in a Ring

## What the video shows
- `[J]`: Stock Dragoons on low ground fire at two tanks on a cliff. Nearly half the shots at the left high-ground target miss, and the right target under Dark Swarm takes no damage at all.
- `[K]`: With the behavior changed, the bullets curve in flight and all six shots hit both targets, killing them.
- `[L]`: Firing at the center tank spreads EMP and Ensnare in a ring over the High Templar on all four outer sides.

## Concepts
```
 Weapons.dat - Behavior = 8
        │
        ├─▶ ① Skip the hit check ── never rolls Dark Swarm or high-ground misses
        ├─▶ ② 14-point orbit     ── each shot flies to the next of 14 points around the target
        │
        ▼ when it bursts at an orbit point
 ③ Two coordinates split ── bullet position is the orbit point, target coordinate is the target's center
        ├─ effects that burst at the bullet position 2·3·5·8·10·24     → spread in a ring
        └─ effects that burst at the target coordinate 11·12·13·17·22 → collapse to the center
```

### ① Skip the hit check — among homing bullets, only behavior 8 never rolls a miss
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)
- Bullet creation branches on [Weapons.dat - Behavior](reference.md#eud-656670). Flying bullets (`0`, `1`, `7`) and bullets that appear on the target (`2`, `4`) all roll misses for Dark Swarm (100%) and for firing from low to high ground (about 47%), and set a miss mark.
- Behaviors `3`, `5`, `6`, `8` and `9` all skip this check. Among them, only `8`, the behavior Valkyrie rockets use, works as a homing bullet, so with [Weapons.dat - Effect](reference.md#eud-6566f8) at `1` (Normal Hit), it becomes a direct shot that pierces Dark Swarm and high ground 100% of the time.
- Only two fields change, and no trigger loop is needed. The video changes the Dragoon weapon `66` (Phase Disruptor).

```eps
function armBeh8DirectPierce(wepId) {
    if (canArmBeh8Weapon(wepId) == 0) return 0; // verified homing graphic, weapon 103 excluded
    _captureOrig(wepId);                         // save the original values of the 6 weapon fields
    bwrite(DAT_WEP_BEH + wepId, 8);              // Behavior: 8
    bwrite(DAT_WEP_EXP + wepId, 1);              // Effect: Normal Hit
    return 1;
}
```

### ② 14-point orbit — each shot goes to the next point around the target
- A behavior-8 bullet uses an internal counter on the shooter to cycle through a fixed 14-point offset table (entries 0–13; entry 14 is a `(0, 0)` end marker). The offsets reach up to 54 pixels horizontally and 53 vertically, and the farthest point (36, 52) is about 63 pixels from the center. The cycle repeats every 14 shots.
- The destination is clamped inside the map edges every frame.
- The rule that refuses to fire once bullets exceed 80% of the bullet pool applies only to the Valkyrie weapon `103` (Halo Rockets). Other weapons given behavior 8 are not limited by it.
- In direct-hit mode the bullet still curves along this orbit, but it is judged as a direct hit and lands on the target. If the target dies mid-flight and the target becomes empty, the bullet switches to flying straight to the last coordinate and ends there, so the game does not crash.

### ③ Two coordinates split — effects that ring out and effects that collapse
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)
- When a behavior-8 bullet reaches an orbit point and bursts, the engine leaves the bullet's actual position at that point and overwrites only the target-coordinate field with the target unit's center.
- Effects that burst at the bullet position, `2`, `3`, `5`, `8` (EMP Shockwave, 64-pixel radius), `10` (Ensnare, 64-pixel radius) and `24`, spread in a ring over the 14 points. For splash (`2`, `3`, `5`, `24`), set the radii with [Weapons.dat - Splash Inner Radius](reference.md#eud-656888), [Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8) and [Weapons.dat - Splash Outer Radius](reference.md#eud-657780).
- Effects that burst at the target coordinate, `11` (Plague), `12` (Stasis Field), `13` (Dark Swarm), `17` (Disruption Web) and `22` (Maelstrom), collapse to a single center point when aimed at a unit.
- So aiming at one central enemy is enough to wipe the [Shield Points](reference.md#cunit-60) and [Energy](reference.md#cunit-a2) of a whole surrounding ring with EMP, or to lay an Ensnare barrier that sets [Ensnare Timer](reference.md#cunit-116) on every side. Lower [Weapons.dat - Cooldown](reference.md#eud-656fb8) to cycle faster (the video uses `6`).

```eps
function isOrbitRingExplosion(expType) {
    if (isValidExplosionId(expType) == 0) return 0;            // reject 19, 20, 23 and 25+
    if (expType == 2 || expType == 3 || expType == 5) return 1;   // splash, nuclear
    if (expType == 8 || expType == 10 || expType == 24) return 1; // EMP, Ensnare, air splash
    return 0;                                                     // 11, 12, 13, 17, 22 collapse
}

function armBeh8OrbitRing(wepId, expType) {
    if (canArmBeh8Weapon(wepId) == 0 || isOrbitRingExplosion(expType) == 0) return 0;
    _captureOrig(wepId);
    bwrite(DAT_WEP_BEH + wepId, 8);
    bwrite(DAT_WEP_EXP + wepId, expType);
    return 1;
}
```

## Caveats
- **Weapon tables are shared by every player.** Behavior, Effect, the three splash radii and Cooldown apply to every unit using that weapon. Give the technique its own dedicated weapon so allies and enemies do not share it, and restore the original values as soon as you are done.
- **For the ring, use only effects `2`, `3`, `5`, `8`, `10` and `24`.** `11`, `12`, `13`, `17` and `22` collapse to the center when aimed at a unit, and unhandled values (`19`, `20`, `23`, 25 and up) crash the game when damage is processed.
- **Use only weapons whose bullet graphic is a verified homing missile.** Bullets with [Weapons.dat - Graphics](reference.md#eud-656ca8) `158`, `159`, `160` or `162` have a start script that sends `sigorder 1` after `wait 1`. Using a graphic that sends `sigorder 1` without waiting leaves the bullet stuck at the firing spot without bursting.
- **Do not use the Valkyrie weapon `103`.** The 80% bullet-pool limit applies to that weapon only.
