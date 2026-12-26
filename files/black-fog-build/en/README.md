# Buildings Placed Straight onto Black Fog

## What the video shows
One SCV stands next to black fog that has not been explored yet.

- Locked (`[J]`, slot type Human), the Supply Depot placement on the black fog is red and blocked.
- Unlocked (`[K]`, slot type Neutral), the same spot turns green at once. Clicking it sends the SCV walking into the fog to start a Supply Depot; minerals drop from 500 to 400 and the building's HP rises.
- `[L]` moves to the next unexplored spot and repeats the comparison.

## Concepts
```
 ① One slot-type byte  ── Player Type 2 (Human) → 7 (Neutral)
        │
        ▼ building placement preview and construction check
 ② Fog check skipped   ── all five fog checks first ask "is this a human slot?"
        │                  if not, they zero the explored/visible conditions or skip the check entirely
        ▼
 ③ Slot types 4 and 7  ── both keep triggers and manual control; use 4 with combat/training, 7 for trigger Order
        │
        ▼
 ④ Other build rules   ── terrain, collision, cost, requirements and worker reachability stay stock
```

### ① One slot-type byte — the switch for building on black fog
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

[Player Type](reference.md#player-08) is a fixed field inside the global player info table, which has one 36-byte entry per player (P1 at `0x57EEE8`, then `p*36` apart). A human player is `2`. Changing just this byte to `7` (Neutral) opens building placement on black fog without touching any data table or cheat flag. Writing `2` back blocks it again at once.

```eps
function enableBlackFogBuild(playerId) {
    if (playerId >= 8) return 0;                  // P1–P8 only
    const addr = 0x57EEE8 + playerId * 36;        // Player Type
    if (hasSaved[playerId] == 0) {
        savedSlot[playerId] = bread(addr);        // save the original value
        hasSaved[playerId] = 1;
    }
    bwrite(addr, 7);                              // Neutral
    return 1;
}
```

### ② Fog check skipped — only human slots are checked
The placement preview and the construction check call five fog checks: the normal tile grid, unit collision and current vision, the unexplored check for gas geysers, Zerg creep buildings, and Nydus Canal exit placement.
- All five first check whether the slot type is `2` (Human).
- If it is not, they set the explored mask (`1 << (p + 8)`) and current-vision mask (`1 << p`) to `0`, or skip the unexplored-tile loop entirely. So the spot turns green even on black fog and the build order is accepted.

### ③ Slot types 4 and 7 — triggers and manual control keep running
When choosing which players run triggers, only slot types `1`, `2`, `3`, `4` and `7` pass. Writing `0`, `5` or `6` stops that player's triggers.
- Of the passing values, `1` (Computer) meets the condition for attaching guard AI so units walk back to their post or react on their own, and `3` turns the player into a rescue target.
- `4` does not become a rescue target, and trigger execution, mouse and hotkey control, and black-fog building keep working. Trigger `Order` actions skip units of players set to `4`.
- `7` keeps trigger execution, mouse and hotkey control, and normal vision updates. While set to `7`, units that finish, spawn or are transferred to that player do not seek enemies on their own, and if such a unit or a friendly unit within 96 pixels takes a hit, the player type changes to `1` (Computer). For maps that train units or fight while unlocked, use `4` instead of `7`.

### ④ Other build rules — everything but fog stays stock
Even with slot type `7`, map edges, buildable terrain, unit collision, resource/supply/Pylon/creep requirements, and whether a ground worker can reach the target tile are still checked.
- Clicking a valid black-fog tile sends the SCV into the fog with [Build (SCV)](reference.md#dat-orders-30); on arrival it places the building and moves on to [Is Building (SCV)](reference.md#dat-orders-33).

### Moving the camera
While the slot type is `7`, `CenterView` does not run for that player. Switch it back to `2` just before, then restore it right after, and the camera moves in the same frame.

```eps
function centerViewSafe(playerId, loc) {
    const addr = 0x57EEE8 + playerId * 36;
    const prev = bread(addr);
    if (prev != 2) bwrite(addr, 2);               // briefly a human slot
    const cp = getcurpl();
    setcurpl(playerId); CenterView(loc); setcurpl(cp);
    if (prev != 2) bwrite(addr, prev);            // restore in the same frame
    return 1;
}
```

## Caveats
- **The slot type affects every check that treats the player as human.** Not just building placement, but anything else that asks whether the slot is human changes too. It is game state shared by all players, so in multiplayer every client must write the same value in the same frame.
- **Some actions are skipped while unlocked.** `CenterView`, `Transmission`, `PauseGame` and `UnpauseGame` do not run for that player (`DisplayText` works). Move the camera by briefly restoring `2` as shown above, and always restore the original value right before `Victory` or `Defeat`.
- **UI classification can change.** While unlocked, the default leaderboard tally and the F10 diplomacy screen may treat the player as a non-human slot.
- **Use only P1–P8 (`0–7`).** Keep the index below `8` so nothing is written into the P9–P12 entries.
- **Do not combine it with a survival cheat.** This method does not touch cheat flags, but if the map separately turns on a survival cheat bit, it can interact with combat damage handling for non-human slots.
- **Zerg Drones and Protoss Probes have not been verified.** Building directly on black fog has only been shown with a Terran SCV.
