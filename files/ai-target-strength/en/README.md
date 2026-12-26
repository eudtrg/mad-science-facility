# Choosing What Computer Units Shoot First

## What the video shows
The top ground lane has three computer Hydralisks in the middle, an SCV on the left and a Siege Tank on the right. The bottom air lane has three computer Scouts in the middle, an Overlord on the left and a Battlecruiser on the right. The on-screen text counts the AI units firing at each side.

- At first, stock behavior: the Hydralisks shoot the Siege Tank and the Scouts shoot the Battlecruiser.
- `[J]` raises the SCV and Overlord strength to 30000, and all six attackers turn their fire to the weak units on the left. `[K]` raises the Siege Tank and Battlecruiser to 30000 and fire swings back to the right.
- `[L]` restores the stock values and they pick the Siege Tank and Battlecruiser on the right again.

## Concepts
```
 When a computer unit picks an enemy to shoot
        │
        ▼
 ① Table choice    ── attacker itself in the air → air strength table, on the ground → ground table
        │
        ▼
 ② Scoring         ── (strength << 7) ÷ max(1, HP + shields) · highest score is shot first
        │
        ▼
 ③ When it applies ── tables are computed once at start, reread on new engagements, lost targets, rescans
        │
        ▼ with a strategic AI script running too
 ④ Region threat   ── the same tables drive defense calls, attacks and retreats
```

### ① Table choice — the attacker's own flight decides the table
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

When a unit with a computer AI ([AI Data](reference.md#cunit-134) non-zero) picks a target, the engine chooses which table to read first by whether **the attacker itself** is in the air ([Status Flags](reference.md#cunit-dc) `0x04`), not the target.
- Air attackers read [AI Air Target Strength by Unit Type](reference.md#eud-6bb210) first, ground attackers read [AI Ground Target Strength by Unit Type](reference.md#eud-6bb5a0) first, and they fall back to the other table only when the value is not valid.
- Both are global tables of 228 entries, 4 bytes per unit type. Units.dat is not touched.

```eps
const AI_AIR_STRENGTH_BASE = 0x6BB210;     // global table: strength seen by air attackers
const AI_GROUND_STRENGTH_BASE = 0x6BB5A0;  // global table: strength seen by ground attackers

function setAirStrength(uid, val) {
    if (uid >= 228) return 0;
    if (val == 0 || val > 30000) return 0;  // block 0 and anything above 30000
    backupUnitStrength(uid);                // back up the stock value on first change
    dwwrite(AI_AIR_STRENGTH_BASE + uid * 4, val);
    return 1;
}
```

### ② Scoring — strength divided by health
Each candidate scores `(strength << 7) / max(1, current HP + shields)` and the highest is shot first. Stock strengths are small values derived from weapons and health, so raising one type to 30000 outweighs distance and health differences and pulls fire onto that type.
- A Bunker (`125`) adds `cargo slots × Marine strength`, and a Medic (`34`) adds `Marine strength` to its score.

### ③ When it applies — rereading tables computed once
→ Concept card: [Current order](concepts/current-order.md)

Both tables are computed only once at game start from Units.dat weapons and health, and the engine never rewrites them during the match. So whatever a trigger writes stays.
- Regular combat units owned by a computer player ([Player Type](reference.md#player-08) `1`) get a guard AI attached automatically when created or handed over. They read these tables immediately, even without `RunAIScript`.
- A unit already shooting a target in range ([Order Target Unit](reference.md#cunit-5c)) keeps it only if that target can attack back. If it is shooting a worker, an unarmed unit or a target that cannot attack it, it picks again from the strength table on each target check, and the new values also apply when it starts a new engagement, when its target dies or leaves range, and when its order searches for a target again.
- Only stock combat orders are involved, so no rock (the boulder that appears over a unit when a missing animation is called) shows up.

### ④ Region threat — the strategic AI reads the same tables
On maps that also run a strategic AI through `RunAIScript`, the same two tables feed region threat totals on unit creation and damage, defense troop calls, attack launches and retreat decisions. Changing the values also changes where the computer sees danger and how much it gathers.

## Caveats
- **Never write `0`.** The strategic AI's defense call loop adds up the strengths of units on its defense list until it reaches the required threat. If every listed unit has strength `0`, the sum never grows and the game freezes.
- **Keep values within 1–30000.** Target scores compare `(strength << 7)` as signed 32-bit values, so with very large or negative strengths a nearly dead target falls to a negative score and drops out. The non-campaign strategic AI multiplies region threat by a 1.5 attack bonus and stores it in 16 bits. A single unit above 43690 overflows on its own (`50000 × 1.5 = 75000 → 9464`). One unit at 30000 becomes 45000, which fits, but a region's total can still overflow: a total of 60000 becomes 90000 at 1.5×, which wraps to 24464 in 16 bits.
- **Both tables are shared by every computer player.** They apply at once to the targeting and threat judgment of every computer slot among P1–P8. They are not used for human units' auto-attacks ([AI Data](reference.md#cunit-134) `0`).
- **Marine strength also feeds Bunker and Medic scores.** Changing the Marine (`0`) value changes their aggro too.
- **Back up the stock values on the first change.** When a round restarts or ends, restore the 228 × 2 entries from the backup.
