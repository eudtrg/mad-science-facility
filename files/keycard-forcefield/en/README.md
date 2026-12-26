# Keycard Force Field With Per-Player Access

## What the video shows
A gate two Warp Gates wide sits in the middle of a rectangular fortress wall. Three red (P1) Marines and three blue (P2) Marines walk from left to right. The on-screen text counts how many passed and how many were blocked.

- `[J]` Red walks straight through the gate, and blue is stopped in front of it.
- `[K]` Flipping two bytes reverses it: blue passes and red is blocked.
- `[L]` Returns to the starting state.

## Concepts
```
 Building the gate (once)
   CreateUnit P1 → GiveUnits P12               neutral owner
   Status Flags |= 0x00400000 | 0x04000000     collision bit 22 + invincible
   sprite Player ID = 8                        virtual channel (empty slot number)
        │
        ▼ when a ground unit reaches the gate
 ① Collision bit 22 ── pathing · move collision · pushing split into "pass if hostile"
 ② Virtual channel  ── a neutral gate reads its sprite color slot as the owner
        │               Player Alliances [moving unit's owner][channel]
        ├─ 0 (hostile) ──▶ pass through     open
        └─ 1 (allied)  ──▶ normal collision closed
 ③ Building footprint ── no unwalkable tiles are created → when open, units pass all the way
```

### ① Collision bit 22 — hangs a door on a bit nothing uses
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
Three places in the engine — the pathfinding obstacle check, the move collision check and the push candidate collector — look at bit 22 (`0x00400000`) of the obstacle's [Status Flags](reference.md#cunit-dc). Yet nothing in the game ever sets or clears this bit. Once turned on, it stays.
- If the moving unit is hostile (alliance value `0`) to an obstacle with the bit on, pathfinding and the move check return no collision (`0`), and the push candidate collector builds its list without that gate. So units walk straight through the middle of the gate, and pathfinding routes across the door too.
- If allied (`1`), it drops to normal collision and the unit hits a solid wall.
- Since the open state is a "hostile" result, also turn on invincibility (`0x04000000`). Without it, passing units attack the door.
- No per-frame collision loop runs. The bit is set once; after that only the one byte from ② changes.

```eps
// Set the channel and bits once on a P12-owned gate (address gateU)
function configureKeycardGate(gateU, gateCh) {
    if (gateCh >= 12) return 0;
    if (bread(gateU + 0x4C) != 11) return 0;                  // P12 neutral only
    bwrite(dwread(gateU + 0x0C) + 0x0A, gateCh);              // sprite's Player ID: virtual channel
    dwwrite(gateU + 0xDC, dwread(gateU + 0xDC) | 0x04400000); // bit 22 + invincible
    return 1;
}
```

### ② Virtual channel — uses an empty slot number as the key
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)
When the obstacle's owner ([Player ID](reference.md#cunit-4c)) is `11` (P12 neutral), the collision hostility check reads the unit's sprite team color slot ([Player ID](reference.md#csprite-0a), `0`–`11`) as the owner instead. It then compares the byte at `moving unit's owner × 12 + channel` in the [Player Alliances](reference.md#game-e544) table with `0`.
- Even in a full 8-player 4v4 game, giving empty slot numbers `8`, `9` and `10` as channels runs three separate keycard gates without using up a single player slot.
- Switching access is that one byte: `0` is open, `1` is locked.

```eps
// Fixed position inside the global Player Alliances table (12×12, from 0x58D634): row = player, column = gate channel
function setGateAccess(playerId, gateCh, allowPass) {
    if (playerId >= 12 || gateCh >= 12) return 0;
    if (allowPass != 0) bwrite(0x58D634 + playerId * 12 + gateCh, 0);  // hostile = pass
    else bwrite(0x58D634 + playerId * 12 + gateCh, 1);                 // allied = blocked
    return 1;
}
```

### ③ Building footprint — the floor is not blocked
→ Concept card: [Unit collision boxes and building footprints](concepts/collision-box.md)
When a building is placed on the map, the engine only updates the spatial search lists and the construction occupancy marks; it does not touch the terrain's unwalkable tiles. So even a building with a 0-pixel collision gap, like the Protoss Warp Gate (`189`, 96×64), lets ground units pass all the way through when opened with bit 22, and becomes a gapless wall when locked.

## Caveats
- **Gates on the same channel open and close together.** [Player Alliances](reference.md#game-e544) is a table shared by all players, so every gate on channel `G` follows that player's single `(P, G)` byte. This byte and the gate sprite's [Player ID](reference.md#csprite-0a) feed directly into pathfinding and move collision, so every client must write them in the same frame.
- **Create the gate in an active slot and hand it over, and always turn on invincibility.** Creating it as neutral directly can drop the creation or break the owner list. Always `CreateUnit` in an active slot such as P1, then `GiveUnits` it to P12.
- **Use buildings with no collision gap.** Buildings whose collision box is smaller than their footprint, like the Pylon (`156`), leave gaps between neighbors that small units slip through. Use the Warp Gate (`189`) or Stasis Cell (`168`), which have no gap on either axis; the Armory (`123`) fills only its width and leaves a 9-pixel vertical gap, though no ground unit other than a Scarab is small enough to slip through.
- **Use channels `0`–`11` only; the color follows too.** A channel number is a real player column in the alliance table, so pick an empty slot. The chosen slot's color also shows as the gate sprite's team color.
