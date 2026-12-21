# Enemy Units Hidden or Disguised on the Minimap

## What the video shows
Three P2 Ultralisk squads are on screen. The left one stays normal, the middle one becomes a radar ghost and the right one a minimap spy.

- `[J]`: the middle squad's dots vanish from the minimap and the right squad's dots turn P1's ally color (green). On screen all three squads keep P2's color.
- `[K]`: a location-free `KillUnit` (P2 Ultralisk) kills only the 4 on the left; the 8 in the middle and on the right survive.
- `[L]`: restoring the original lists turns all minimap dots blue again. Pressing `[J]` once more gives the same result.

## Concepts
```
 firstPlayerUnit[P1] → [P1 sentinel (invincible)] → [P2 spy] → [P1 unit] → …
 firstPlayerUnit[P2] → [P2 unit] → [P2 unit] → …
                        [P2 ghost]  in no list at all        (Player ID stays P2 for all)

 ① Minimap       ── walks each player list and draws dots in the list owner's color
 ② Global kill   ── location-free KillUnit and RemoveUnit walk the same lists only
 ③ Death cleanup ── the list head is fixed only by Player ID → splice spies behind a sentinel
```

### ① Minimap color comes from the list
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)
The minimap goes through player numbers `11..0`, starting at [firstPlayerUnit[0..11]](ref:eud-6283f8) and following [Next Player Unit](reference.md#cunit-6c) to draw units. For other players it sets that list's team or player color once before entering the loop, and for the local player it redraws its own list last in the ally color (green). None of the three paths looks at each unit's [Player ID](reference.md#cunit-4c) again.
- A unit removed from its list (radar ghost) vanishes from the minimap.
- An enemy unit placed in the local player's list (minimap spy) is drawn as an ally-colored dot. Placed in another player's list such as P3 or P4, it is disguised in that player's color.
- The owner is unchanged, so on screen it still shows enemy colors and attacks allies.

```eps
// Radar ghost: detach u from the player list it is linked into
function unlinkFromPlayerList(u) {
    const prev = dwread(u + 0x68);                          // Previous Player Unit
    const next = dwread(u + 0x6C);                          // Next Player Unit
    if (prev != 0) dwwrite(prev + 0x6C, next);
    else {
        for (var q = 0; q < 12; q++) {                      // if it was a head, move the head to next
            if (dwread(0x6283F8 + q * 4) == u) dwwrite(0x6283F8 + q * 4, next);
        }
    }
    if (next != 0) dwwrite(next + 0x68, prev);
    dwwrite(u + 0x68, 0);
    dwwrite(u + 0x6C, 0);
}
```

### ② Dodge global kills — location kills still apply
Location-free global `KillUnit` and `RemoveUnit` walk only the `firstPlayerUnit[player]` list and check that each node's [Player ID](reference.md#cunit-4c) is that player.
- A ghost removed from its list is in no list, so it is never hit.
- A P2 spy in P1's list escapes both: `KillUnit(P2)` because it is not in P2's list, and `KillUnit(P1)` because its Player ID is P2.
- `KillUnitAt` and `RemoveUnitAt`, which take a location, find units through the spatial index, so they kill and remove ghosts and spies normally.

### ③ Splice behind an invincible sentinel — when death cleanup cannot fix the head
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
When a unit dies or is removed, the engine's cleanup links the previous node to the next one if [Previous Player Unit](reference.md#cunit-68) is not `0`, but it fixes the list head only when `firstPlayerUnit[that unit's Player ID]` points at the unit. Put a P2 unit at the very front of P1's list (previous `0`), and when it dies P1's list head keeps a freed slot and the game crashes.
- So a spy always goes right behind an invincible P1 sentinel, keeping its previous link nonzero. Before use, check that the sentinel is alive, has the invincible bit (`0x04000000`) in [Status Flags](reference.md#cunit-dc), and sits in its own owner's list.
- New units are inserted at the front of `firstPlayerUnit[owner]`, so P1 units being created and dying does not break the spy's position behind the sentinel.
- List head fields only accept a valid unit start address or `0`, and the previous and next links are written one side at a time. When restoring, first check whether the unit is already in that list (inserting it at the front twice creates a cycle), then fix both links together and put it back at the head of its owner's list.

```eps
// Minimap spy: splice u right behind invincible sentinel sent (u's previous link never 0)
function spliceBehindSentinel(sent, u) {
    if (sent == u || isValidSentinel(sent) == 0) return 0;
    unlinkFromPlayerList(u);
    const oldNext = dwread(sent + 0x6C);   // sentinel's Next Player Unit
    dwwrite(u + 0x68, sent);
    dwwrite(u + 0x6C, oldNext);
    if (oldNext != 0) dwwrite(oldNext + 0x68, u);
    dwwrite(sent + 0x6C, u);
    return 1;
}
```

## Caveats
- **Call it in the same frame for every player.** No global data table is changed; the only global write is [firstPlayerUnit[0..11]](ref:eud-6283f8) (fixed global address `0x6283F8`), shared by all players. Player lists are shared game-simulation state, so always call it from a synced branch in the same frame.
- **Keep the sentinel alive as an off-screen invincible unit.** If the sentinel dies or is removed while a spy hangs behind it, the other player's unit that followed rises to the list head (previous `0`), and the game crashes when that unit dies.
- **Restore the original list before giving or globally removing.** Before targeting the unit with `GiveUnits`, global `RemoveUnit` or `KillUnit`, or cleaning it up, put it back at the head of its owner's list first.
- **Some units never appear on the minimap anyway.** Subunits, traps and doors (`203..213`), Dark Swarm (`202`) and Disruption Web (`105`) are not drawn on the minimap to begin with. A Map Revealer (`101`) does draw a dot, so detaching a vision Map Revealer from its list removes only the minimap dot and keeps the vision.
