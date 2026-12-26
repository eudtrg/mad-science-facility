# Death Cause Detection and Ally Splash Score Rollback

## What the video shows
- `[J]`: a combat kill, a Scourge suicide, a Spider Mine detonation, a mine `KillUnit`, a Consume kill and a `RemoveUnit` happen in turn, and the top counters `Combat`, `Scourge`, `Mine`, `Kill`, `Spell` and `Rem` each go up by one. The five units that die outside combat have their last attacker cell pre-filled with an enemy player number.
- `[K]`: splash from an allied P1 Siege Tank destroys P2's Marine and Gateway. The kill and score tables that went up are rolled back on the same tick.
- Next, a P1 Guardian vanishes right after firing and its bullet lands later; the score is rolled back too, and P1's score total stays 0 throughout. `[L]` resets.

## Concepts
```
 Death frame detected (Main Order ID == 0)
        │
 ① Cause check ── the first match from the top
     HP 0                            → 1 combat (killer = last attacker)
     status bit 0x80000000           → 2 suicide (Scourge, Infested Terran, Scarab)
     Spider Mine + order signal 1    → 3 mine detonation
     Deaths rose this tick           → 4 instant-kill spell (Consume, Broodlings, Infestation)
     otherwise → sprite 0 next tick  → 6 RemoveUnit / still there → 5 KillUnit
        │ if it was a combat death
        ▼
 ② killer is an ally → subtract from the kill and score tables on the same tick
 ③ killer cell empty (posthumous hit) → find the killer from the kill count delta and subtract
```

### ① Cause check — the last attacker cell alone is not enough
→ Concept card: [Current order](concepts/current-order.md) · [Unit status and advanced flags](concepts/unit-flags.md)

[Last Attacking Player](reference.md#cunit-90) is `8` when a unit is created and changes to the attacker's number only on combat hits. It is not cleared by suicide, spell or trigger deaths. So looking only at this cell miscounts a unit that took one enemy hit and then self-destructed or was removed by trigger as a combat kill.

When a new death frame is caught ([Main Order ID](reference.md#cunit-4d) is 0), checking in this order keeps the six causes from overlapping. All of it is synced data, so every player gets the same answer in multiplayer.
- If [HP](reference.md#cunit-08) is 0, it is a combat death and the killer is the last attacker.
- If HP remains and [Status Flags](reference.md#cunit-dc) has `0x80000000` set, it is a suicide: [Zerg Scourge](reference.md#dat-units-47), [Infested Terran](reference.md#dat-units-50) or [Protoss Scarab](reference.md#dat-units-85). The victim's `Deaths` do not go up.
- If it is a [Spider Mine](reference.md#dat-units-13) with `1` (`sigorder 1`) set in [Order Signal](reference.md#cunit-4f), it is a mine detonation. This bit separates it even when a `KillUnit` lands on the same tick.
- If `Deaths` ([Death Table Start](reference.md#game-b274)) for that unit type and owner went up this tick, it is an instant-kill spell such as Consume, Broodlings or Infestation. Units loaded inside a transport shot down in combat also keep HP while raising `Deaths`, so they fall into this branch.
- Everything else is a trigger path. If [Sprite](reference.md#cunit-0c) is 0 on the next tick it was `RemoveUnit`; if the sprite remains during the death animation it was `KillUnit`. Units whose remove timer runs out, such as Broodlings, also look the same as trigger deaths.

```eps
function classifyDeathTick(u, uid, deathsDelta) {
    if (u == 0 || bread(u + 0x4D) != 0) return 0;
    if (dwread(u + 0x08) == 0) return 1;                      // combat
    if ((dwread(u + 0xDC) & 0x80000000) != 0) return 2;       // suicide
    if (uid == 13 && (bread(u + 0x4F) & 1) != 0) return 3;    // mine detonation
    if (deathsDelta > 0) return 4;                            // instant-kill spell
    if (dwread(u + 0x0C) == 0) return 6;                      // RemoveUnit
    return 5;                                                 // KillUnit (recheck next tick)
}
```

### ② Rolling back ally splash — the engine ignores alliances
The engine's kill and score bookkeeping only excludes `killer == victim owner` and never looks at the 12×12 [Player Alliances](reference.md#game-e544) table. So a death from allied splash still raises these tables:
- Always the unit type / killer cell of [Killed Unit Counts Table](reference.md#game-87b4).
- For unit victims [Number of Units Killed](reference.md#game-2db4) and [Score Kill Total](reference.md#game-2e14); for buildings [Number of Buildings Razed](reference.md#game-2f04) and [Razings Score](reference.md#game-2f64); for production buildings [Number of Factories Razed](reference.md#game-3024) as well.
- One kill raises 3 or 4 tables depending on the victim type; destroying a Marine and a Gateway together raises all six.

On the same tick a combat death is caught, check whether the killer and the victim's owner are allied, read the victim type's [Units.dat - Group Flags](reference.md#eud-6637a0) (unit `0x08`, building `0x10`, production building `0x20`) and [Units.dat - Kill Score](reference.md#eud-663eb8), and subtract exactly from the matching tables. Clamp so nothing goes below 0.

```eps
function rollbackAllyKill6Tables(killer, victimOwner, uid) {
    if (killer >= 8 || victimOwner >= 12 || uid >= 228 || killer == victimOwner) return 0;
    if (bread(0x58D634 + killer * 12 + victimOwner) == 0) return 0;  // not allied
    const gf = bread(0x6637A0 + uid);
    const dscore = wread(0x663EB8 + uid * 2);
    subClamp(0x5878A4 + (uid * 12 + killer) * 4, 1);
    if ((gf & 0x08) != 0 || uid == 35 || uid == 36) {      // units (incl. Larva, Egg)
        subClamp(0x581EA4 + killer * 4, 1);
        subClamp(0x581F04 + killer * 4, dscore);
    } else if ((gf & 0x10) != 0) {                          // buildings
        subClamp(0x581FF4 + killer * 4, 1);
        subClamp(0x582054 + killer * 4, dscore);
    }
    if ((gf & 0x20) != 0) subClamp(0x582114 + killer * 4, 1);  // production buildings
    return 1;
}
```

### ③ Posthumous hits — finding kills with an empty killer cell
If the unit that fired a bullet disappears before it hits, the engine clears the bullet's shooter pointer ([source](reference.md#cbullet-64)) to 0. That bullet does not touch [Last Attacking Player](reference.md#cunit-90), so only a unit that was never hit before stays at `8`, while the kill count table and the unit kill count and score still go up on the shooting player's side. A unit already hit by another enemy keeps that enemy's number, so the check below either fails to roll back the tables or subtracts from the wrong player.
- For a combat death whose last attacker is `8` or more, compare that unit type's cell of [Killed Unit Counts Table](reference.md#game-87b4) with the previous tick's record for each allied player.
- The player whose count went up is the killer. Roll back that player's tables on the same tick, the same way as in ②.
- For this, record the kill count cells (players 0–7) of the tracked unit types at the end of every frame.

## Caveats
- **The kill and score tables are read by the whole game.** Scoreboards, leaderboards and `Kills` conditions read them directly. Always clamp so they never drop below 0, and subtract only once per combat death where the players are allied and `killer != victim owner`.
- **`KillUnit` and `RemoveUnit` are settled one tick later.** On the tick `RemoveUnit` is called the sprite may still be there. Check again on the next tick whether the sprite is 0 before the final verdict.
- **Update the kill count record at the end of every frame.** If the record lags even one frame, the posthumous hit's increase is missed.
- **Run death frame detection every tick.** If you catch deaths by walking unit slots, catch them before a dead unit's slot is reused by another unit.
