# Nydus Canal Wormholes Between Different Owners

## What the video shows
Three areas each hold one Nydus Canal pair, and `[J]`, `[K]` and `[L]` switch between them.

- P1 Zerglings on the left enter the P1 entrance and pop out of the enemy (P3) exit on the right. Then P3 Zerglings enter on the right and come out of the P1 canal on the left.
- P1 Zerglings escape into a neutral (P12) invincible exit and cannot come back. A trigger kills the left P1 entrance, and the distant invincible exit blows up with it.
- One `GiveUnits` on a small location covering only the left entrance makes the right P12 exit, 256 pixels away, belong to P3 as well; giving it back to P1 makes both P1's. After the last scene, `[L]` keeps flipping ownership.

## Concepts
```
 Map file UNIT section (36 bytes per unit)
   Canal A  owner P1   serial 1  partner 2  ⇄  Canal B  owner P3/P12  serial 2  partner 1
        │
        ▼ loader at game start
 ① Owner-blind link      ── finds the partner serial and writes each canal as the other's exit
        │
        ▼ during the game
 ② Entrance-only entry   ── a Zerg ground unit sharing the entrance's owner exits through anyone's canal
 ③ Shared life and owner ── entrance dies, the invincible exit dies; entrance changes hands, the far exit follows
```

### ① Owner-blind link — one partner serial joins two canals
→ Concept card: [CHK chunks and map load order](concepts/chk-chunks.md)

The map file's UNIT section describes each preplaced unit in 36 bytes. Write the two Nydus Canals (`134`) like this:
- Give each canal a unique serial at record `+0x00`, and put the partner's serial in `+0x20` on both sides so they point at each other. Turn on the Nydus link bit `0x0200` in the link flags at `+0x0A`.
- Give the pair different owners at `+0x10`. The demo mixes P1 (`0`), P3 (`2`) and P12 (`11`).
- After creating every unit, the loader makes a second pass, finds the partner serial and writes each canal's unit address into the other as its exit. On a Nydus Canal, the [Resource - Resource Count](reference.md#cunit-d0) field holds this exit address.
- It never checks that the two buildings share an owner and never syncs their owners, so the cross-owner link stays as written.
- A canal is a `2x2` building: center it at `tileX × 32 + 32`, `tileY × 32 + 32`, on walkable ground more than 64 pixels in from the map edge.

### ② Entrance-only entry — exits through someone else's canal
The stock [Enter (Nydus Canal)](reference.md#dat-orders-47) order checks that the entering unit and the entrance canal have the same [Player ID](reference.md#cunit-4c), that both canals are completed and linked, and that the unit is a Zerg ground unit. It checks neither the exit's owner nor vision at the exit.
- With a P1/P3 pair, each side enters its own canal and comes out in the other side's base: a Trojan wormhole straight into the enemy.
- With a P1/P12 pair, only P1 can enter. The canal it comes out of is neutral, so it cannot go back in: a one-way escape.
- Players just right-click their own entrance with Zerg ground units as usual. Terran and Protoss units that right-click their own canal only walk up and stop beside it without entering.

```eps
// Entry is allowed when the entrance owner matches and the two canals are linked, whoever owns the exit (Zerg ground units only)
function canUnitEnterNydus(unit, entrance) {
    if (isAliveUnit(unit) == 0) return 0;
    if (isAliveNydus(entrance) == 0) return 0;
    const exitUnit = dwread(entrance + 0xD0); // linked exit
    if (isAliveNydus(exitUnit) == 0) return 0;
    if (bread(unit + 0x4C) != bread(entrance + 0x4C)) return 0;
    return 1;
}
```

### ③ Shared life and owner — neither invincibility nor distance helps
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
- To make an exit invincible, put `0x0010` in record `+0x0C` (valid state flags) and `+0x1A` (state flags). When the game starts, that canal gets invincible `0x04000000` in its [Status Flags](reference.md#cunit-dc).
- When a Nydus Canal dies, it removes its linked partner at once without checking the invincible flag. Destroying only the entrance blows up the distant invincible exit too.
- Giving a Nydus Canal away with a standard `GiveUnits` also gives the linked partner to the same new owner, ignoring the location bounds and the partner's old owner. One line on a `64x64` location covering only the entrance takes the far exit outside the location as well.
- Ordinary triggers such as `KillUnitAt` and `GiveUnits` are enough to set this off. Nothing writes to memory during the game.

## Caveats
- **Pick a partner owner whose slot actually spawns.** UNIT units belonging to an empty human slot (such as P2) are not created at game start, so the link breaks. Use a computer slot that always spawns even in single player (P3 in the demo) or neutral (P12).
- **Align the placement.** If the center is off the 32-pixel grid, within 64 pixels of the map edge or on unwalkable ground, units cannot come out of the exit.
- **Canals can be placed off creep.** A Nydus Canal does not lose HP even when placed on bare ground.
- **Invincibility does not stop the partner's death.** An invincible exit still dies when its entrance dies. If the exit must survive, make the entrance invincible too.
- **Ownership triggers spread to the partner.** A `GiveUnits` that hits one canal changes the owner of its partner outside the location too. Keep other ownership triggers in the map from touching the canals.
