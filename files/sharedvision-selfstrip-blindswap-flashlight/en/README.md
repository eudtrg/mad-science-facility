# Vision Swapped Between Two Players

## What the video shows
P1's red squad is on the left, P2's blue squad on the right.

- Part 1: With vision swapped, P1's own red squad sinks into fog on P1's screen and gets deselected, and only the area around the blue squad is lit. P2's screen is the reverse.
- Part 2: P1's vision is cut off entirely. Only at the moment an enemy fires at a P1 unit does the 1 tile around the attacker flash like a muzzle flash. Then the area around a single unit lights up like a flashlight, and inside that light a 0-sight P1 Observer finds a cloaked Dark Templar so allies can kill it.
- Part 3: Vision returns, and both players can select their own squads again.

## Concepts
```
 Shared Vision (global table, a 4-byte mask per player)
        │
 ① Strip the own bit        ── terrain vision never forces the owner bit → after a swap, your own squad sinks into fog
        │
 ② Blackout and muzzle flash ── with mask 0 all vision goes dark, but hit handling ignores shared vision and opens 1 tile around the attacker
        │
 ③ Unit flashlight          ── only the one unit with Parasite Flags set paints that player's vision
        │
 ④ The detector's own bit   ── detection forces the owner bit, so even a 0-sight Observer detects cloaked units in the light
        ▼
 Fog of War Update Counter = 1 after every change → applied next frame
```

### ① Strip the own bit — terrain vision does not force the owner bit
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

[Shared Vision (target-index / trigger-owner bits)](reference.md#game-fc) is a fixed entry in the global table, 4 bytes per player (table start `0x57F1EC` + player×4). When painting a unit's vision, the engine computes who it reveals to as `Parasite Flags | shared vision[owner] | the shared vision of each player seeing it through Parasite`, and never adds `1 << owner` separately.
- Set shared vision[P1] = `0x02` and shared vision[P2] = `0x01`, and P1's units light only P2's bit while P2's units light only P1's bit.
- Sprite drawing, deselection and click hit-testing have no exception for the owner either. Friendly units whose own tile bit is off sink straight into fog, get deselected, and cannot be picked by click or drag.
- Right after changing the value, write `1` to [Fog of War Update Counter](reference.md#eud-51ce98) so it applies next frame.

```eps
function applyCrossSwap(playerA, playerB) {
    dwwrite(0x57F1EC + playerA * 4, (1 << playerB) & 0xFF); // A's units give vision to B only
    dwwrite(0x57F1EC + playerB * 4, (1 << playerA) & 0xFF); // B's units give vision to A only
    dwwrite(0x51CE98, 1);                                   // fog recompute next frame
}
```

### ② Blackout and muzzle flash — hits bypass shared vision
- Drop shared vision[P1] to `0` and terrain vision for all of P1's units goes dark.
- When a unit is hit by an enemy, hit handling ignores shared vision and directly opens `1 << victim's owner` within 1 tile of the attacker's position.
- So even in total blackout, the 1 tile around the attacker flashes on the moment the enemy fires, and allies already in range can fire back.

### ③ Unit flashlight — the parasite slot as a one-unit allow-list
During a blackout, put `0x01` in one unit's [Parasite Flags](reference.md#cunit-121) and only that unit paints P1's bit. Only the area around it opens like a flashlight.
- Per the formula in ①, the shared vision of the player seeing through Parasite (P1) is added too, but P1's shared vision is `0`, so only P1's bit remains.
- There is no need for a separate player to receive vision, so no empty player slot is used.

```eps
function setFlashlight(u, viewerMask) {
    bwrite(u + 0x121, viewerMask & 0xFF);   // Parasite Flags: only this unit gives vision to viewer
    dwwrite(0x51CE98, 1);
}
```

### ④ The detector's own bit — a 0-sight Observer detecting
Unlike shared vision, cloak detection always keeps `| (1 << owner)`.
- So even a P1 [Protoss Observer](reference.md#dat-units-84) with 0 terrain sight detects a cloaked [Protoss Dark Templar (Unit)](reference.md#dat-units-61) within range as long as the flashlight has opened the tile ([Visibility Status](reference.md#cunit-e4) bit 0).
- Allies can then fire at the detected Dark Templar and kill it.

## Caveats
- **The shared vision table and the fog counter are shared by every player.** Write both only in synced triggers that run on every client in the same frame.
- **Keep masks at `0xFF` or below.** Fog painting rejects masks of `0x100` or more, so always clip shared vision and [Parasite Flags](reference.md#cunit-121) values with `& 0xFF`. Write `1` to the fog counter right after a change so you do not wait for the 100-frame cycle.
- **The multiplayer diplomacy window (F11) can overwrite the value.** If a player touches the diplomacy window, shared vision gets rewritten. While this effect is on, check the value every 16 ticks and rewrite it, setting the fog counter to `1`, only when it has drifted.
- **Turn off team shared vision first if the map starts with it.** On maps whose Force settings enable shared vision, run `RunAIScript("Turn OFF Shared Vision for Player N")` once at start to detach the local vision cache, or the asymmetric vision will not show properly.
- **The flashlight unit shows a parasite marker.** Parasite Flags is originally the Queen's Parasite slot, so selecting that unit shows the parasite indicator in its status panel.
