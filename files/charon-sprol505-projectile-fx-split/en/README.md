# Per-Player Impact Effects on One Weapon

## What the video shows
P1's Alan Schezar on the left and P2's on the right fire the same weapon at targets.

- Ground impact scene: with the same weapon, the left side bursts into a blue Recall vortex and the right side into a red nuclear blast. Pressing `[J]` swaps the two sides' explosions.
- Air trail scene (`[K]`): one side's missile leaves stock smoke, while the other side's missile alternates smoke and Scarab explosions mid-flight, drawing a two-color striped trail.
- `[L]` returns to the ground impact scene.

## Concepts
```
 ① Clear the hero bit  ── remove Alan Schezar's hero mark so only the Charon Boosters byte decides
 ② Make it a projectile ── turn the ground weapon into a flying bullet that spawns an effect sprite on impact
        │
        ▼ every time the bullet runs sprol in flight or on impact
 ③ Re-read the Charon byte ── if the shooter's Charon Boosters is not 0, sprite 505 is spawned instead
        │
        ▼
 ④ Pick the two looks   ── put safe effect images in 365 (stock side) and 505 (swapped side)
```

### ① Clear the hero bit — keep range, keep only the split
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

When the engine computes acquisition and weapon range, only the normal Goliath (body `3`, turret `4`) checks Charon Boosters. Alan Schezar (body `17`, turret `18`) only checks for the expansion. The bullet script's sprite spawn command `sprol`, however, first checks the shooting player's Charon Boosters when the shooter is a Goliath or Alan Schezar body (`3`, `17`), and only checks the hero bit (`0x40`) and expansion when that value is `0`.
- Clear only the `0x40` bit in Alan Schezar's (`17`) [Units.dat - Advanced Flags](reference.md#eud-664080).
- The path that always swapped for an expansion hero is closed, and the one Charon Boosters byte alone decides the swap with no effect on range.

### ② Make it a projectile — a bullet that spawns an effect on impact
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

- Set [Weapons.dat - Graphics](reference.md#eud-656ca8) of Alan Schezar's ground weapon `9` to `167`, a bullet that runs `sprol 365` on impact.
- Set the same weapon's [Weapons.dat - Behavior](reference.md#eud-656670) to `1` (flying bullet). Left as instant, no impact effect appears.
- The air trail scene uses Alan Schezar's air weapon `10` as is; it leaves smoke with `sprol` periodically while flying.

### ③ Re-read the Charon byte — each bullet splits on the value at that moment
Even when the turret (`18`) fires, the engine writes the body (`17`) into the bullet's source. After that, every time the bullet script runs `sprol`, the engine re-reads the shooting player's Charon Boosters, and if it is not `0` it spawns sprite `505` regardless of the sprite number in the script.
- That byte is the 9th byte (upgrade 54, `+ player × 15 + 8`) of each player's 15-byte row in [BW Upgrades Researched (46-60)](reference.md#game-1023c). `0` gives the stock sprite, `1` gives `505`.
- Weapon `9`, which runs `sprol` once on impact, becomes a per-player explosion and sound.
- Weapon `10`, which runs `sprol` periodically in flight, makes a striped trail when the byte is flipped between `0` and `1` every 6 frames: a single missile already in the air alternates smoke and explosions.
- Triggers do nothing per bullet. Only the byte changes.

```eps
// Global BW Upgrades Researched table: 15 bytes per player, +8 is Charon Boosters (54)
function setCharonLevel(player, level) {
    const val = (level != 0) ? 1 : 0;
    bwrite(0x58F32C + player * 15 + 8, val); // 0: sprite 365, 1: 505
}

// Called every 6 frames, a missile in flight leaves a striped trail
function toggleCharon(player) {
    const addr = 0x58F32C + player * 15 + 8;
    bwrite(addr, (bread(addr) == 0) ? 1 : 0);
}
```

### ④ Pick the two looks — only safe effect images
→ Concept card: [Images and iscript](concepts/iscript.md)

What `sprol` creates is a pure decorative sprite with no unit or bullet context. It runs only its Init animation and frees itself at the final `end`.
- Put the Charon `0` look in sprite `365`'s [Sprites.dat - Image](reference.md#eud-666160) and the `1` look in the same field of sprite `505`.
- The video uses Recall vortex `391` for `365` and nuclear blast `318` for `505`, and switches `505` to Scarab explosion `444` for the striped trail scene.
- If the shooter dies while its bullet is in flight, the engine clears that bullet's source. `sprol` sees this and falls back to the unswapped stock sprite, so it stays safe.

## Caveats
- **Use only the 7 safe images.** They must be pure visual effects whose Init ends with `end`, such as `318`, `391`, `544`, `556`, `998`, `444` and `215`. An image with `sigorder`, `domissiledmg`, `useweapon` or unsafe `imgul`/`imgol` reads a null pointer on the tick the decorative sprite updates and crashes the game.
- **The data used is shared by the whole map.** Sprite `505` also changes the Valkyrie missile (weapon `103`) trail, `365` the Mutalisk and Queen impact effect, and weapon `9` the ground weapon of every Alan Schezar.
- **The Charon Boosters byte is that player's real upgrade value.** The swap only happens when the shooter is a Goliath or Alan Schezar and only changes visuals and sound. But if the same player also has normal Goliaths, their bullet looks change too and their air range grows as with Charon Boosters.
- **The swapped sprite is always owned by player 0.** To avoid team-color confusion, choose remapping-type effect images that do not use team color.
- **Decorative sprites are capped at 499.** For massed fire, use weapon `9`, which bursts once on impact, or short effects (`556` 7 frames, `444` 10 frames, `998` 18 frames).
