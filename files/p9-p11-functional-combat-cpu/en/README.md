# P9–P11 Units Firing Through the Fog

## What the video shows
The same scene runs in two windows (P1 and P2). On the left are 3 P9 Marines and 2 Zealots; on the right are 4 P1/P2 Marines and a cloaked P1 Dark Templar.

- At first the P9 squad has attack orders but stands there without firing a shot.
- Pressing `[J]` makes the P9 squad close in and kill the 4 Marines and the cloaked Dark Templar.
- `[K]` is a two-way fight between a mixed P9/P10 squad and a P1/P2 squad that fires back, with losses on both sides. Both windows play out identically to the end.

## Concepts
```
 P9–P11 units (player numbers 8–10)
   sprite vision has only 8 bits for P1–P8 ── the attack vision check always says "not visible"
        │
 ① Create and make hostile ── create as P1–P8 and hand over, set two alliance cells to enemy
        │
        ▼
 ② Reset to the first state ── Attack Unit's first state skips the vision check for units with no AI
        │                       reset the state to 0 every tick so they only take this path
        ▼
 ③ Cloaked targets          ── detection bits are 32-bit, so P9–P11 bits fit
                               hold the recalculation timer back before it wipes those bits
```

### ① Create and make hostile — sets up a P9–P11 squad
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)
- `CreateUnit` straight into P9–P11 fails silently. Create in one of P1–P8 (P3 in the demo) and hand over with `GiveUnits` in the same tick. To remove them, `RemoveUnit` can target P9–P11 directly.
- [Player Alliances](reference.md#game-e544) is a 12×12 byte table. Write `0` to both `extended player × 12 + opponent` and `opponent × 12 + extended player` to make both sides enemies.
- P9–P11 are outside the strategic AI slots (0–7). Do not hand them to an AI script; triggers command them by feeding targets one by one.

### ② Reset to the first state — sidesteps the 8-bit vision wall
→ Concept card: [Current order](concepts/current-order.md)

A sprite's [Visibility Flags](reference.md#csprite-0c) holds only 8 bits, for players 0–7. When attacking, the vision check builds the attacker bit (`1 << owner`) and then looks only at the low 8 bits, so with owner 8–10 the result is always `0`. That is why P9–P11 units in a normal attack state do not fire even with an enemy right in front of them.
- The first state of [Attack Unit (Normal)](reference.md#dat-orders-10) ([Main Order State](reference.md#cunit-4e) `0`) skips this 8-bit check for units whose [AI Data](reference.md#cunit-134) is empty, going through target tracking straight to firing the weapon.
- Resetting the state to `0` every tick makes the unit take only this path each frame, so it chases and fires at targets beyond the black fog. Leave the state at `1` and it hits the vision check and freezes.
- Put the target in [Order Target Unit](reference.md#cunit-5c), and copy the target's current position into [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a) every tick. Clear `0x08000000` in [Status Flags](reference.md#cunit-dc) so automatic retargeting does not interfere.

```eps
// Every tick, make P9–P11 unit u fire at targetU
dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xF7FFFFFF); // no automatic retargeting
wwrite(u + 0x58, wread(targetU + 0x28));          // Order Target X
wwrite(u + 0x5A, wread(targetU + 0x2A));          // Order Target Y
dwwrite(u + 0x5C, targetU);                       // Order Target Unit
bwrite(u + 0x4E, 0);                              // state 0: skips the 8-bit vision check
bwrite(u + 0x4D, 10);                             // Attack Unit (Normal)
```

### ③ Cloaked targets — put P9–P11 into the 32-bit detection bits
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Unlike the 8-bit vision check, the cloak check builds `1 << owner` as a 32-bit value and tests the target's [Visibility Status](reference.md#cunit-e4). So extended-player bits really do fit.
- If the target is cloaked ([Status Flags](reference.md#cunit-dc) `& 0x300`), set `0x100` (P9), `0x200` (P10) or `0x400` (P11) in Visibility Status.
- When the target's [Secondary Order Timer](reference.md#cunit-91) reaches 0 (a 31-frame cycle), the engine rewrites the detection bits from P1–P8 detection results and drops the target of any attacker whose bit is gone.
- Setting the bit again every tick while holding that timer at `30` keeps the recalculation from arriving, so even a permanently cloaked Dark Templar gets hit and killed without interruption.

### Why turret units are left out
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md)

For units like Tanks and Goliaths whose [Units.dat - Subunit 1](reference.md#eud-6607c0) is not `228` (none), the actual firing is done separately by the turret subunit. This method only gives orders to the body, so the turret's order still hits the vision wall; filter those units out when picking units to command.

## Caveats
- **The alliance table applies per player.** Making them enemies changes the relation between every unit of that extended player and the opponent at once.
- **Kills by P9–P11 do not count toward kill score.** The engine tallies kill score and kill counts only for `player < 8`, so [Score Kill Total](reference.md#game-2e14) stays at 0. If you need kill detection, count it yourself with the victim's [Death Table Start](reference.md#game-b274) value or triggers. The victim's death count still goes up normally.
- **Units with turrets and defensive buildings are not covered by this method.** Use only units whose body fires directly, like Marines, Zealots, Zerglings, Hydralisks, Dragoons and Mutalisks.
- **It only holds if rewritten every tick.** Miss any one of state `0`, target position, detection bit or detection timer, and from that tick the vision check or detection recalculation stops the firing.
- **Do every write in shared triggers.** Writing under per-window conditions splits the game. Run through the same triggers, the fight ends with the same result in every window.
