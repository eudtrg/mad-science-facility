# Stair-Step Plague and One-Burst Irradiate

## What the video shows
- `[J]` Plague with a 100-HP step hits an Archon (201 HP, 350 shields, 250 matrix, 10 armor) and a Battlecruiser (250 HP, 250 matrix, 10 armor). The Archon goes through 101 and stops at 1, the Battlecruiser goes through 150 and stops at 50, and their shields and matrix do not drop at all.
- `[K]` A Science Vessel casts Irradiate on a Siege Tank, a mechanical unit. In one cycle a 50,000-HP Ultralisk boss and its organic escort fall, while the tank is untouched. Then, with no cast, writing only the timer silently blows up a second boss.
- `[L]` The weapon tables are restored and each scene can be replayed.

## Concepts
```
 8-frame status cycle
   ├─ ① Plague tick      ── skips the normal damage pipeline and subtracts (damage << 8) / 76 from health
   │                        if remaining health is at or below that step, it does not subtract → stops short of death
   │
   └─ ② Irradiate tick   ── deals (damage << 8) / cooldown to nearby organic units, ignoring armor
                            cooldown 1 → all at once, and the cloud disappears on the same tick

 ③ Applying without a cast ── write the timer directly; Cycle Counter 7 pulls it to the next frame
```

### ① Stair-step Plague — cuts only health in fixed steps
→ Concept card: [Status timers and disable checks](concepts/status-timers.md), [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

Every 8-frame cycle (the tick where [Cycle Counter](reference.md#cunit-122) passes `7` and wraps to `0`), a Plague tick runs if [Plague Timer](reference.md#cunit-11a) is above 0.
- This tick skips the normal damage pipeline entirely. After checking only invincibility, it computes the per-tick amount `step = (damage << 8) / 76` (in 1/256 HP units) and subtracts it straight from [HP](reference.md#cunit-08), but only when `step < current health`.
- It never reads [Shield Points](reference.md#cunit-60), Defensive Matrix ([Matrix Damage Absorption](reference.md#cunit-112), [Matrix Timer](reference.md#cunit-114)), armor, damage multipliers or Acid Spores.
- Writing `76 × step` to the Plague entry (weapon `60`) of [Weapons.dat - Damage Amount](reference.md#eud-656eb0) makes each step an exact whole number of HP. The field is 2 bytes, so the step can be `1..862`.
- Once remaining health is at or below the step, no more is cut, so it does not pin to 1 but stops at `(initial HP - 1) mod step + 1`. With a 100 step, 201 goes through 101 to 1, and 250 goes through 150 to 50.
- The stock cast [Use Ability (Plague)](reference.md#dat-orders-144) also lands on buildings. The stock cast skips the caster, invincible units and burrowed units, so for burrowed units write [Plague Timer](reference.md#cunit-11a) directly.

```eps
function setPlagueStepHp(stepHp) {
    if (stepHp == 0 || stepHp > 862) return 0;    // 76 × 862 ≤ 65535
    wwrite(0x656EB0 + 60 * 2, stepHp * 76);        // Plague weapon damage
    return 1;
}
```

### ② One-burst Irradiate — cooldown 1 dumps everything in the first cycle
When Irradiate hits, it fills the target's [Irradiate Timer](reference.md#cunit-118) with the Irradiate entry (weapon `34`) of [Weapons.dat - Cooldown](reference.md#eud-656fb8). Every 8-frame cycle after that, it lowers the timer by 1 and deals `(damage << 8) / cooldown` to organic units within 32 pixels. This damage ignores armor, does not reveal fog and raises no under-attack alert.
- With cooldown `1` and damage `65535`, the full damage (exactly 65,535 HP) lands in the first cycle. The timer hits 0 on the same tick, so the cloud overlay is removed right away.
- A non-organic host takes no damage. Cast on a mechanical unit, the host survives untouched and only the organic units around it fall.
- Larvae, Eggs, Lurker Eggs and burrowed units other than the host are not hit. If the host is inside a transport, units inside that same transport are checked.

```eps
function setIrradiateBurst(dmg, cd) {
    if (cd < 1) cd = 1;                            // 0 divides by zero and crashes
    if (dmg > 65535) dmg = 65535;
    wwrite(0x656EB0 + 34 * 2, dmg);                // Irradiate weapon damage
    bwrite(0x656FB8 + 34, cd);                     // Irradiate cooldown = timer length
}
```

### ③ Applying without a cast — write the timer directly
- The stock [Use Ability (Irradiate)](reference.md#dat-orders-143) cannot target buildings. For buildings, write [Irradiate Timer](reference.md#cunit-118) directly.
- Writing `1` to [Irradiate Timer](reference.md#cunit-118) detonates it on the next 8-frame cycle with no cast sound and no cloud. Also writing `7` to [Cycle Counter](reference.md#cunit-122) makes it go off on the very next frame.
- Plague works the same way: write the remaining tick count to [Plague Timer](reference.md#cunit-11a), and write `7` to [Cycle Counter](reference.md#cunit-122) to start right away.

## Caveats
- **Irradiate's cooldown must be at least 1.** Each tick divides by this value, so `0` divides by zero and crashes the game if any unit is irradiated. Check this entry before writing the timer directly, too.
- **The weapon tables are shared by the whole map.** While [Weapons.dat - Damage Amount](reference.md#eud-656eb0) and [Weapons.dat - Cooldown](reference.md#eud-656fb8) are changed, every player's Plague and Irradiate use the same step and burst settings. Restore the original values when done.
- **Plague does not leave exactly 1 HP.** The final health is some value between `1/256` and the step. Invincible units are not affected.
- **To remove the sound too, write the timer directly.** A stock Irradiate plays its cast sound once on hit; only the tick damage is free of alerts and fog reveal.
- **Not every organic unit in range falls.** Larvae, Eggs, Lurker Eggs and burrowed units other than the host are skipped. If the host is inside a transport, the inside of that transport is checked, not the outside.
