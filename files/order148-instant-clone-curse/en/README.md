# Instant Clones From Any Unit and an Invincibility-Piercing Curse

## What the video shows
A Siege Tank and a Reaver on the left, a Marine and an enemy Battlecruiser in the middle, and a Science Vessel with three bosses (a Battlecruiser, an invincible Archon frozen in stasis and an invincible Ultralisk) on the right.

- `[J]`: the Siege Tank and the Reaver each make two hallucinations on the spot. The tank is copied with its turret, the Reaver with the Scarabs inside it.
- `[K]`: a Marine with 0 energy copies the enemy Battlecruiser and gets two friendly Battlecruiser hallucinations.
- `[L]`: the bosses on the right blow up one after another. The invincible Archon in stasis dies at once, the Battlecruiser dies from a single Defensive Matrix, and the invincible Ultralisk dies a second later. Another `[L]` respawns the bosses and clears the hallucinations with the blue fade, and the sequence runs once more.

## Concepts
```
 ① Hallucination order ── order 148 checks neither caster type, research nor target owner
        │                  with energy filled in, any unit makes 2 hallucinations of the target, owned by the caster
        │
 ② Remove Timer        ── the moment Remove Timer goes from 1 to 0: Die order, through invincibility and transports
        │
 ③ Secondary order 149 ── as soon as any of 11 spell states appears: Die order
```

### ① Hallucination order — clones with no research and no High Templar
→ Concept card: [Current order](concepts/current-order.md)
The order 148 ([Use Ability (Hallucination)](reference.md#dat-orders-148)) handler never checks whether the caster is a High Templar, whether the tech is researched, or whether the target is friendly.
- **Energy**: fill [Energy](reference.md#cunit-a2) to the Hallucination ([Hallucination](reference.md#dat-techdata-20)) value in [Techdata.dat - Energy Cost](reference.md#eud-656380) × 256 (stock 100 → 25600), and even non-casters pass. Right after casting, the engine takes the cost back, so energy returns to 0.
- **Casting**: write the target to [Order Target Unit](reference.md#cunit-5c), `0` to [Main Order State](reference.md#cunit-4e), `0` to [Order Queue Timer](reference.md#cunit-85) and `148` to [Main Order ID](reference.md#cunit-4d). Clearing `0x1000` (no-break) and `0x2000` (attack lock) in [Status Flags](reference.md#cunit-dc) keeps the return from stalling when cast mid-attack, so it does not clone endlessly.
- **Owner**: clones are always owned by the caster ([Player ID](reference.md#cunit-4c)). Copying an enemy gives two friendly, 0-supply hallucinations.
- **Self-clone**: when the target is the caster itself, the target position equals the current position, so the facing check (5/256) is skipped. Even a Siege Tank in siege mode (`30`), which cannot turn, clones itself in one tick. Tanks and Goliaths with turrets are copied along with their turret subunit.
- **Hangar contents**: the branch that also copies hangar contents is open only for the Reaver (`83`) and the Warbringer (`81`), not for Carriers. Cloning a Reaver also copies its Scarabs inside and out (up to `2 × (1 + 10) = 22` slots at once when full), while cloning a Carrier gives two hallucinations with 0 Interceptors.
- It calls no cast animation, so no rock appears.

```eps
function castInstantClone(caster, target) {
    const cost = wread(0x656380 + 20 * 2) * 256;  // Hallucination energy cost (stock 25600)
    if (wread(caster + 0xA2) < cost) wwrite(caster + 0xA2, cost);
    const st = dwread(caster + 0xDC);
    if ((st & 0x3000) != 0) dwwrite(caster + 0xDC, st & 0xFFFFCFFF); // clear no-break and attack lock
    dwwrite(caster + 0x5C, target);  // clone target (itself = one-tick self-clone)
    bwrite(caster + 0x4E, 0);
    bwrite(caster + 0x85, 0);        // skip the 9-frame wait
    bwrite(caster + 0x4D, 148);      // Use Ability (Hallucination)
}
```

### ② Remove Timer — Die at the moment it goes from 1 to 0
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
For both visible units and hidden units inside transports and Bunkers, the engine decreases the [Remove Timer](reference.md#cunit-110) of completed units (Status Flags `0x01`) by 1 every frame.
- Even with no hallucination bit or secondary order, it issues order 0 ([Die](reference.md#dat-orders-0)) the moment the timer goes from `1` to `0`.
- Die passes every exception (no-break `0x1000`, attack lock `0x2000`, the disable check, invincible `0x04000000`) and kills in the same frame. Invincible bosses, buildings, targets in stasis, lockdown or maelstrom, and passengers in transports and Bunkers are all executed.
- Writing `0` directly instead skips the countdown branch, so the timer is simply cleared with no death. Use it to cancel a countdown execution.

### ③ Secondary order 149 — a curse that kills on one spell
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)
Writing `149` ([Script (Hallucination)](reference.md#dat-orders-149)) to [Secondary Order ID](reference.md#cunit-a6) makes this secondary order run every frame, outside the disable check. It ignores Remove Timer and executes the unit with Die as soon as any of these 11 fields is non-zero:
- [Matrix Damage Absorption](reference.md#cunit-112), [Stim Timer](reference.md#cunit-115), [Ensnare Timer](reference.md#cunit-116), [Lockdown Timer](reference.md#cunit-117), [Irradiate Timer](reference.md#cunit-118), [Stasis Timer](reference.md#cunit-119), [Plague Timer](reference.md#cunit-11a), [Storm Timer](reference.md#cunit-11b), [Parasite Flags](reference.md#cunit-121), [Blind State](reference.md#cunit-123), [Maelstrom Timer](reference.md#cunit-124).
- It works on real enemy heroes, invincible bosses and buildings with no hallucination bit. One 0-damage buff or debuff kills them.
- Writing `23` lifts the curse. Writing `23` to an actual hallucination works the other way, keeping it from vanishing to a single spell.

## Caveats
- **Do not execute a turret subunit on its own.** Executing a turret ([Units.dat - Advanced Flags](reference.md#eud-664080) `0x10`) directly clears only the turret's side of the link, leaving the body's [Sub Unit](reference.md#cunit-70) pointing at a dead address, and the game crashes. Target the body; the engine then safely destroys the turret along with it.
- **Do not turn on the hallucination bit (`0x40000000`) on real units.** On death it skips the supply and unit count deduction, so supply leaks for good. Neither curse touches that bit, so supply comes back normally. They do not go through the normal combat kill path, though: the death effect and supply refund work, but `Deaths` counts and [Kill Count](reference.md#cunit-8f) do not go up.
- **Do not put secondary order 149 on units that are producing.** Overwriting a building or unit whose Secondary Order ID is `38` or `63` (production in progress) skips cleanup of the unit being made.
- **Execute passengers with the Remove Timer.** Secondary order 149 does not run on hidden units inside transports and Bunkers.
- **Casters must be P1–P8, and the engine rejects some targets.** Order 148 only accepts casters whose Player ID is below 8. The engine refuses invincible or stasis-frozen units, buildings and Interceptors (`73`) as clone targets. No global table is changed, so there are no side effects on other units or players.
