# High Templar Direct Scarab Artillery

## What the video shows
- Act 1: the High Templar uses the `[T]` Psionic Storm button on the enemy base behind a Pylon wall, and a Scarab blast (100 damage) goes off right there.
- `[K]` Act 2: with Disruption Webs on both the High Templar's side and the enemy base, the strike still fires, and with the upgrade it deals 125 damage.
- `[L]` Act 3: the click lands on ground where 2 friendly Zealots and 4 enemy Marines are packed together. Only the Marines fall; the Zealots are unharmed.

## Concepts
```
 Psionic Storm cast (order 142: passes the 9-tile range and 75-energy checks)
        │  hands over Orders.dat - Animation 232
        ▼
 ① Extended slot 232 ── this entry in the High Templar's script is only useweapon 82 + sigorder 1
        │               creates a Scarab bullet at the clicked position with no Scarab unit
        ▼
 ② Bullet creation   ── passes the Disruption Web allow-list · applies the Scarab damage upgrade
        │
        ▼
 ③ Friend-or-foe and release ── same-player non-targets are spared · release the caster stuck in state 2
```

### ① Extended slot 232 — a Scarab bullet instead of a storm
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md), [Images and iscript](concepts/iscript.md)
The common spell handler checks the Psionic Storm range (9 tiles, 288px) and tech cost ([Psionic Storm](reference.md#dat-techdata-19), 75 energy) in order 142 ([Use Ability (Psionic Storm)](reference.md#dat-orders-142)), then hands the [Orders.dat - Animation](reference.md#eud-664d40) number to iscript as an animation number with no upper-limit check.
- Change it from the stock `7` to `232`. Entry 232 of iscript `158`, shared by the High Templar, Tassadar and Aldaris, runs only `useweapon 82` and `sigorder 1`, with no frame change or random call, then moves on to the idle loop.
- So it creates no Scarab unit and spawns a [Scarab](reference.md#dat-weapons-82) bullet right at the clicked position ([Order Target X](reference.md#cunit-58) / [Order Target Y](reference.md#cunit-5a)). The bullet script (`292`) deals the blast damage after 7 frames and removes itself after 8.
- The circular impact marker is hidden in the stock game (invisible and silent). Setting sprite `370`'s [Sprites.dat - Visible](reference.md#eud-665c48) to `1` shows it on screen.

```eps
// Back up the two stock bytes, then change them
origOrd142Anim = bread(0x664D40 + 142);
origSpr370Vis  = bread(0x665C48 + 370);
bwrite(0x664D40 + 142, 232);  // Orders.dat - Animation: storm → direct Scarab slot
bwrite(0x665C48 + 370, 1);    // Sprites.dat - Visible: show impact marker
```

### ② Bullet creation — through webs, with the upgrade
- When the caster is inside a Disruption Web's area (`0x8000` in [Status Flags](reference.md#cunit-dc)), the bullet creator only lets allow-listed weapons through, and `82` is on that list. The strike fires even with the High Templar trapped inside a web.
- The blast damage reads the weapon's linked upgrade, [Scarab Damage](reference.md#dat-upgrades-35), as is. The base 100 becomes 125 normal damage at level 1.

### ③ Friend-or-foe and release — precise support, and getting out of state 2
→ Concept card: [Current order](concepts/current-order.md)
- The enemy-only splash check skips damage only when the hit unit has the same player number as the attacker and is not the direct target ([Order Target Unit](reference.md#cunit-5c)). Clicking ground or an enemy leaves your own Zealots next to it unharmed.
- Entry 232 does not send `sigorder 2`, so the caster stays in order 142 state 2 after firing. A move or stop command, or recasting after the 45-frame cooldown, makes the engine clear the attack-start flag.
- To release it at once, clear `0x08` in [Movement Flags](reference.md#cunit-20), remove `0x01` from [Order Signal](reference.md#cunit-4f) and add `0x02`, and write `0` to [Order Queue Timer](reference.md#cunit-85). On the next frame it moves on to order 2 ([Guard (Normal)](reference.md#dat-orders-2)) or a Shift-queued order.

```eps
function releaseCasterIfDone(u) {
    if (bread(u + 0x4D) == 142 && bread(u + 0x4E) == 2) {  // stuck in storm order state 2
        var sig = bread(u + 0x4F);
        if ((sig & 1) != 0) {                              // sigorder 1 after firing
            bwrite(u + 0x20, bread(u + 0x20) & 0xF7);      // clear attack-start flag
            bwrite(u + 0x4F, (sig & 0xFE) | 2);            // inject sigorder 2
            bwrite(u + 0x85, 0);                           // process next frame
            return 1;
        }
    }
    return 0;
}
```

## Caveats
- **Both fields are shared by the whole map.** Animation applies to every player's Psionic Storm cast. Visible `1` on sprite `370` also shows a 6-frame circular impact marker for all 19 weapons sharing bullet flingy `172` ([White Circle (Invisible)](reference.md#dat-flingy-172)): Scarab, flamethrower, Warp Blades, Spider Mine, Disruption Web, Stasis, Irradiate and more. When you need stock behavior, restore the backed-up values (`7`, `0`) or turn off just the marker.
- **Block Infested Kerrigan.** She is the only non-Templar unit with a stock Psionic Storm button, and since she uses iscript `20`, entry 232 jumps out of valid range and crashes the game. Restrict casters to the High Templar (`67`), Tassadar (`79`) and Aldaris (`87`), and on maps where Kerrigan appears, cancel her back to order 2 every frame the moment she enters order 142.
- **Clicking your own unit or dropping near allies hurts them.** Clicking ground or an enemy spares same-player non-target units next to it. But targeting your own unit directly, or dropping it near an allied player's (P2 and so on) units, deals the full 100–125 damage.
