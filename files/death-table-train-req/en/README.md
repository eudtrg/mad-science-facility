# Train Buttons Unlocked by Death Counts

## What the video shows
With the Barracks selected, each step is advanced and `[M]` (Marine) and `[F]` (Firebat) are pressed. The on-screen text shows the current condition, the death counts and whether the button is open.

- `[J]`: The Marine is judged by the Probe death count. At 0 the Marine button is grey and pressing it trains nothing; at 1 the button opens and a Marine actually trains.
- `[K]`: The Firebat is judged by the sum of Zealot and Dragoon death counts. `0 + 0` and `3 + (-3)` stay locked; `4 + (-3)` sums to 1 and opens.
- `[L]`: A Marine requiring Stim Packs opens when the tech-pass bit is set. With the plus-one bit set, death count -1 locks and 0 opens, and the Firebat opens even without an Academy.

## Concepts
```
 Unit Reqs data
   Marine    0000 | 0208 FFFF …                (0x208 = 456 + 64 Probe)
   Firebat   0020 | 0209 FF01 020A FFFF 0070   (Zealot + Dragoon; the Academy word remains but is not read)
                     │ plain word n
                     ▼
 Completed Unit Counts Table + 48 × n   ── n < 456: completed unit count
                     │ n = 456 + uid runs past the table
                     ▼
 Death Table Start [evaluated player][uid]
                     │ FF01 adds the next value in 32 bits → accumulator 0 means fail
           ┌─────────┴─────────┐
           ▼                   ▼
     grey train button     train command refused     (same evaluator)
```

### ① Table layout — start offsets are filled on first evaluation
→ Concept card: [Requirement table](concepts/unit-reqs.md)

[Unit Reqs data](reference.md#eud-514178) is an array of 2-byte words laid out as `unit id, condition words, FFFF`. The per-unit start offset [Units.dat - Dat Requirement Offset](reference.md#eud-660a70) is `0xFFFF` at first, and the first time the engine evaluates a condition it scans the table on `FFFF` boundaries and fills them all at once.
- The Marine's conditions start at word 2 (fixed spot `0x51417C` in the requirement table) and the Firebat's at word 75 (`0x51420E`).
- Writing `0xFFFF0208` over the Marine's first two words ends its condition with a single Probe death count.

### ② Plain words — read past the completed count table into the death table
A plain word `n` (not an operator, `0xFF01` and up) reads the evaluated player's completed unit count entry `n`, that is, `48 × n` bytes into [Completed Unit Counts Table](reference.md#game-5cf4).
- There is no upper bound check on `n`. [Death Table Start](reference.md#game-b274) sits exactly 456 units' worth (`0x5580` bytes) after that table, so `456 + uid` points at the same player's `Deaths[player][uid]`.
- There is one condition line, but the entry read is separate for each evaluated player.

```eps
function deathReqWord(uid) {
    if (uid >= 228) return 0;
    return 456 + uid;                     // past the completed count table into deaths
}

function setFirebatReqDeathSum(uid1, uid2) {
    if (uid1 >= 228 || uid2 >= 228 || isReqIndexReady() == 0) return 0;
    wwrite(0x51420E, deathReqWord(uid1)); // where the stock Barracks check was
    wwrite(0x514210, 0xFF01);             // add the next value
    wwrite(0x514212, deathReqWord(uid2));
    wwrite(0x514214, 0xFFFF);             // stop here; the Academy word is not read
    return 1;
}
```

### ③ Sum and verdict — an accumulator of 0 locks
When `FF01` follows a plain word, the accumulator is kept and the next operand is added in 32 bits. If the accumulator is 0 when the chain ends, the condition fails.
- So `3` plus `0xFFFFFFFD` (-3) is 0 and locks, while `4` plus -3 is 1 and opens.
- The Firebat line becomes `0020 | 0209 FF01 020A FFFF`, and the Academy word `0070` left after it is never evaluated.

### ④ Two rule flag bits — tech pass and plus one
Two bits of [Cheat Flags](reference.md#eud-6d5a6c) change how conditions evaluate.
- Bit `0x1000`: tech research condition words (`FF25`) pass even when unresearched. Changing the Marine condition to `0x0000FF25` (Stim Packs) lets this one bit open and close it.
- Bit `0x2000`: adds 1 to the accumulator before adding a plain word. A death count of 0 becomes 1 and opens; -1 becomes 0 and locks.

### ⑤ Buttons and commands share the evaluator — grey buttons cannot be bypassed with packets
→ Concept card: [Command card](concepts/button-set.md)

The command card button color and the train command receiver call the same evaluator. A grey button is refused even if the command packet is sent directly.
- Writing `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) re-evaluates the buttons on the next screen refresh. Change only the death count and call this, and that player's button opens or locks.
- Units already in the production queue are not re-evaluated.

## Caveats
- **The requirement table and rule flags are game-wide.** Every player's Marine and Firebat conditions change together; only the death counts read are per player. Bit `0x1000` also passes every unit's tech conditions, tech research buttons and tech use conditions. Bit `0x2000` changes every unit's unit-count and add-on conditions, so the stock Firebat button opens without an Academy too. Both bits are 0 at match start, and the 100-frame vision update in multiplayer does not clear them. Entering a cheat in single player replaces the whole flag value.
- **Constraints of overwritten or cut-off stock words are lost.** The spot overwritten by a death or tech word (the Barracks check `FF02 006F`) and stock words left after `FFFF` (`FF08`, `FF05`, Academy `0070`) are not evaluated. The table packs unit lines with no gaps, so words cannot be inserted; change things only within the original word count.
- **Put a mid-line `FFFF` only after start offsets are filled.** If you insert `FFFF` mid-condition while the start offset is still `0xFFFF`, the first evaluation reads the following word (`FF08` and so on) as the next unit id and writes outside the start offset table. Swapping in a tech condition with the same word count, and restoring, have no such limit. Values written to the table on the map's first frame do not stick, so write them on a later frame.
- **When start offsets get filled can differ per client.** Screen refreshes that draw train buttons also evaluate conditions, so if you write as soon as they are filled, only the client that showed the production building first changes its table and verdicts can split. Write after an evaluation that runs on every client in the same frame (such as handling a train command) has passed once. Behavior in multiplayer games has not been verified yet.
- **Pick death counters from unit ids the map does not use.** If that unit actually dies in combat, its death count rises and the condition changes.
