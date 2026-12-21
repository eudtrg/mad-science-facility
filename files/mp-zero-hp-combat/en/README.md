# Non-Lethal Attacks That Never Touch HP

## What the video shows
Six P1 Marines fire at a P2 Zealot (4 shields) and a P2 Marine.

- In non-lethal mode, only the Zealot's shields chip away and refill; the HP of the Zealot and the P2 Marine stays put. P2's return fire, on the other hand, brings down P1 Marines normally.
- Restoring just P1's slot type byte, the same Marines kill the P2 Marine first and then the Zealot.

## Concepts
```
 ① Cheat bit 0x4        ── the Power Overwhelming bit; stays until the game ends, even in multiplayer
        │ while on
        ▼
 ② Attacker slot ≠ 2    ── both damage stages take the "zero HP damage" path
        │                   (only shields lose 0.5 per hit; HP loss is 0/256)
        ▼
 ③ Slot 7 (Neutral)     ── triggers, manual control and vision intact; only "not human" is met
        │
        └─ set the slot back to 2 and it is lethal from that moment
```

### ① Cheat bit — once on, it stays for the whole game
Bit `0x4` of [Cheat Flags](reference.md#eud-6d5a6c) is the Power Overwhelming bit. In multiplayer, the per-frame cleanup only clears the vision cheat bits (Black Sheep Wall, War Ain't What It Used To Be) and leaves this one alone. Once set, it stays until that game ends and is cleared only when a new game starts.

```eps
function enableZeroHpMode() {
    dwwrite(CHEAT_FLAGS, dwread(CHEAT_FLAGS) | CHEAT_POWER_OVERWHELMING);  // |= 0x4
    return 1;
}

function setNonLethalAttacker(playerId) {
    if (playerId >= MAX_ACTIVE_PLAYER) return 0;
    bwrite(PLAYER_SLOT_TYPE + playerId * PLAYER_STRIDE, SLOT_NEUTRAL);     // 7
    return 1;
}

function setLethalAttacker(playerId) {
    if (playerId >= MAX_ACTIVE_PLAYER) return 0;
    bwrite(PLAYER_SLOT_TYPE + playerId * PLAYER_STRIDE, SLOT_HUMAN);       // 2
    return 1;
}
```

### ② Two damage stages — non-human attackers cannot reduce HP
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)

Damage is handled in two stages. Both check whether bit `0x4` is on and whether the attacking player's [Player Type](reference.md#player-08) is not `2` (human).
- The first stage zeroes the incoming damage and then adds the 0.50 minimum. If the target's [Shield Points](reference.md#cunit-60) is above `0xFF` (1.00 or more), shields lose 0.50 (`0x80`) per hit.
- The 0.50 the shields do not absorb passes to the second stage, which checks the same condition again and turns the amount to subtract into 0. Even the minimum damage floor is gone, so HP loss is exactly `0/256`.
- Attackers with slot type `2` take the normal path in both stages and deal lethal damage in the same frame. When non-lethal and normal players fight in the same game, only the normal side's attacks deal damage: an asymmetric battle.

### ③ Slot 7 — "not human" without side effects
The active-player loop that runs triggers only accepts players whose slot type is `1`, `2`, `3`, `4` or `7`. Values other than `2` have these side effects:
- `1` (computer) lets the computer AI and GuardAI move units. `3` and `4` are rescuable players, so ownership changes hands. `0`, `5` and `6` stop triggers.
- Only `7` (Neutral) meets the "not `2`" condition while keeping triggers, manual control and vision as they are.
- So use `7` to make a player non-lethal and `2` to restore lethal attacks. The fields are 36 bytes apart per player (`0x57EEE8 + 36 × p`).

## Caveats
- **Both values are shared state.** [Cheat Flags](reference.md#eud-6d5a6c) is a map-wide global flag, and [Player Type](reference.md#player-08) is slot state read directly by the synced damage calculation. Every client must write the same value in the same frame; never write them inside a branch split by local player. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- **Every player whose slot is not `2` becomes non-lethal.** With bit `0x4` on, computer and neutral players' attacks also deal zero HP damage. Players who must deal normal damage need slot type `2`.
- **Some triggers are blocked while the slot is `7`.** `CenterView`, `Transmission`, `PauseGame` and `UnpauseGame` do not run for that player. The human checks in leaderboards and alliance handling, and the fog check for building placement, also look for slot `2`, so they behave differently. Before moving the camera or calling `Victory`/`Defeat`, set it back to `2` within the same trigger, call it, and switch back to `7` if needed.
- **Use only `2` and `7`.** `1` lets AI and GuardAI take over units, `3` and `4` trigger rescuable conversion, and `0`, `5` and `6` stop that player's triggers.
- **Protoss shields drop below 1.** Each hit takes 0.50 off while shields are at 1.00 or more, so they can fall to 0.50-0.99 (shown as `0`). Natural regeneration (+7/256 per frame) brings them back to 1.00 in about 19 frames, and HP loss stays `0/256` the whole time.
