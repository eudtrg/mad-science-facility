# A Different Portrait for Each Marine

## What the video shows
The left side is P1's window and the right side is P2's. Six identical Marines and one stock Firebat are clicked in turn.

- The Firebat shows the stock Firebat portrait in both windows.
- Selecting the Marines one by one shows Dark Archon, Corsair, Kakaru, Ragnasaur, Ursadon and Flag 9 in P1's window, and Corsair, Uraj, Khalis, Dark Archon, Flag 5 and Flag 9 for the same Marines in P2's window. The portrait changes the instant you click, and talking portraits animate normally.

## Concepts
```
 Units.dat - Portrait = 82 (flag portrait)
        │ when a unit of that type is selected or clicked
        ▼
 that unit's sprite Player ID (color slot 0–11)
        ├─ 0–7  ─▶ Player Color IDs[slot] = value     ← read only for display (may differ per window)
        │            ├ value 0     → 82 + slot  = 82–89    Flags 1–8
        │            └ value 1–11  → 98 + value = 99–105   Dark Archon · Corsair · Kakaru · Ragnasaur
        │                                                   · Ursadon · Uraj · Khalis
        │                                         106–109  Flags 9–12
        └─ 8–11 ─▶ 98 + slot = 106–109                     Flags 9–12
```

### ① Flag portrait 82 — picks the portrait by looking at the unit
Set the target unit type's [Units.dat - Portrait](reference.md#eud-662f88) to `82`. When the portrait number is `82` and the selected unit is alive, the engine's portrait lookup reads that unit's sprite [Player ID](reference.md#csprite-0a) (0 to 11) instead of the owner [Player ID](reference.md#cunit-4c).
- For slots 0 to 7 it looks up that entry of [Player Color IDs](reference.md#game-10352). A value of `0` returns `82 + slot` (Flags 1 to 8); any other value returns `98 + value` with no lower bound check.
- So values 1 to 7 open portraits 99 to 105, the 7 Brood War portraits (Dark Archon, Corsair, Kakaru, Ragnasaur, Ursadon, Uraj, Khalis). Values 8 to 11 give 106 to 109 (Flags 9 to 12).
- Slots 8 to 11 skip the table and go straight to 106 to 109 (Flags 9 to 12).

```eps
const UNIT_PORTRAIT  = 0x662F88; // Units.dat - Portrait, 2 bytes per unit type
const COLOR_PORT_MAP = 0x58F442; // Player Color IDs entries 0–7, 1 byte each

function setUnitPortraitSlot(u, slot) {     // every client calls this together
    if (u == 0 || slot >= 12) return 0;
    if (dwread(u + 0x08) == 0 || bread(u + 0x4D) == 0) return 0;
    const spr = dwread(u + 0x0C);
    if (spr == 0) return 0;
    bwrite(spr + 0x0A, slot);               // sprite Player ID = color slot
    return 1;
}

function setSlotPortraitCode(slot, code) {  // 12 or above crashes the game
    if (slot >= 8 || code >= 12) return 0;
    bwrite(COLOR_PORT_MAP + slot, code);
    return 1;
}
```

### ② Computed at selection — avoids the same-type reload skip
Swapping [Units.dat - Portrait](reference.md#eud-662f88) every frame tends to load the previous portrait first at the moment of the click, after which the engine sees "the same unit type as before" and skips reloading.
- With `82`, the select and click voice handling combines the unit's [Player ID](reference.md#csprite-0a) and [Player Color IDs](reference.md#game-10352) on the spot. The right portrait appears the instant you click, with no per-frame polling or flicker.

### ③ Different portraits per window — the color mapping table is only read for display
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

[Player Color IDs](reference.md#game-10352) is never read by combat, movement or unit drawing; only the portrait panel and the bar colors on the post-game score screen use it.
- As long as every client writes the sprite [Player ID](reference.md#csprite-0a) the same way, the mapping table can differ per window via [Local Nation ID](reference.md#eud-512684) without desyncing the game.
- Slots 8 to 11 land on 106 to 109, below 110, so both idle and talking portraits play normally.

## Caveats
- **Mapping values of 12 or more crash the game at once.** Writing 12 or more to entries 0 to 7 of [Player Color IDs](reference.md#game-10352) (or entries 0 to 7 of [Player Color Mapping](reference.md#game-12c)) makes the portrait number 110 or higher. The talking portrait path then reads probability bytes past the end of the string pointer table as a pointer and crashes. Keep both slot and value below 12.
- **Every client writes the sprite Player ID together.** It is also used in game logic such as neutral checks. Only the mapping table may differ per window, and never read a locally written mapping value in a synced trigger condition.
- **The tables changed are global.** [Units.dat - Portrait](reference.md#eud-662f88) applies to the whole unit type, and mapping entries 0 to 7 apply to every unit using that slot.
- **The sprite Player ID also changes team color.** A unit given another slot shows that slot's color. Handing it to P1 to P8 with `GiveUnits` resets it to the new owner's color, which changes the portrait too. The mapping table also colors the score screen bars after the game, so reset it to `0` before the game ends.
- **Only the 19 stock portraits are available.** Extending `portdata.dat` is not wired into the engine. The `Transmission` and `TalkingPortrait` trigger actions have no unit pointer, so they only show the default `82` flag.
