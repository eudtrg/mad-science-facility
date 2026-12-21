# Medic Optical Flare Four-Shot Barrage

## What the video shows
- Act 1: after healing as usual, the Medic uses `[F]` on an Archon 9 tiles away, and four Shock Cannon shots slam in one after another, taking 280 off its shield. One right-click move sends it back to auto-healing.
- `[K]` Act 2: against an Archon just 40px away, all four shots still land, regardless of minimum range.
- `[L]` Act 3: with the weapon switched to the Yamato Gun, four shots bring down the airborne Hyperion. The friendly Marine next to it is unharmed.

## Concepts
```
 Medic [F] Optical Flare (order 185: spends 75 energy)
        │  hands over Orders.dat - Animation 161
        ▼
 ① Hidden four-shot block ── an air attack block inside the Medic's script: air weapon shot + 10-frame wait × 4
        │
        ▼
 ② Air weapon field       ── fires Units.dat - Air Weapon as is: no minimum range or cooldown check
        │
        ▼
 ③ Normal behavior kept   ── attack commands become heal-moves; the post-barrage hover ends on one command
```

### ① Hidden four-shot block — an air attack inside the Medic's script
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md), [Images and iscript](concepts/iscript.md)
When the Medic casts Optical Flare with `[F]` (order 185, [Use Ability (Optical Flare)](reference.md#dat-orders-185)), the engine spends 75 energy and then plays the animation number in [Orders.dat - Animation](reference.md#eud-664d40).
- Change it from the stock `7` to `161`. The Valkyrie-style four-shot air attack block built into the Medic's stock script (`360`) runs as is: `wait 1` → start uninterruptible → fire air weapon and wait 10 frames, four times → end uninterruptible → hover loop. The barrage takes 41 frames in total.
- Optical Flare ([Optical Flare](reference.md#dat-techdata-30)) is Brood War tech 30. For each player who will use it, write `1` to the `player × 20 + 6` cell in both [BW Technologies Available (24-43)](reference.md#game-ff60) and [BW Technologies Researched (24-43)](reference.md#game-10050).

```eps
function enableMedicBarrage(weaponId) {
    if (isSafeBarrageWeapon(weaponId) == 0) return 0;
    if (saved == 0) {                               // back up stock 7 and 130
        origOrderAnim = bread(0x664D40 + 185);
        origAirWeapon = bread(0x6616E0 + 34);
        saved = 1;
    }
    bwrite(0x664D40 + 185, 161);       // Orders.dat - Animation: four-shot block
    bwrite(0x6616E0 + 34, weaponId);   // Units.dat - Air Weapon: weapon to fire
    return 1;
}
```

### ② Air weapon field — fires with no checks
- The script's air weapon command reads the weapon number from the Medic's ([Terran Medic](reference.md#dat-units-34)) [Units.dat - Air Weapon](reference.md#eud-6616e0) (stock `130`, none) and passes it straight to the bullet creator. It ignores the weapon's minimum range (64px for the Shock Cannon) and cooldown (75 frames).
- Right before each shot it first checks whether the target pointer is 0. If the enemy dies on shot 1, 2 or 3, the remaining shots are quietly skipped with no crash and no ghost bullets.
- Switch the weapon at runtime with one byte: [Arclite Shock Cannon (Normal)](reference.md#dat-weapons-27) 70 × 4 = 280, [Arclite Shock Cannon (Edmund Duke)](reference.md#dat-weapons-28) 150 × 4 = 600, [Yamato Gun](reference.md#dat-weapons-30) 260 × 4 = 1,040 (hits ground and air, single target, so no friendly fire).

### ③ Normal behavior kept — it stays a healer
→ Concept card: [Current order](concepts/current-order.md)
- The engine's command parser replaces attack (order 8, [Attack](reference.md#dat-orders-8)) and attack-move (order 14, [Attack Move](reference.md#dat-orders-14)) commands sent to a Medic with heal-move (order 177, [Move (Medic)](reference.md#dat-orders-177)). So normal play never enters the missing attack animations.
- After the 41-frame barrage there is no completion signal, so the Medic stays in a hover wait that bobs 0–2px up and down. This bobbing uses the synced random generator, so multiplayer stays in sync.
- A move, stop, heal or recast command makes the engine release the lock, and the Medic returns to normal healing.

## Caveats
- **Both fields are shared by every player's Medics.** Animation and Air Weapon are global tables, so while changed they apply to every Medic and every Optical Flare of every player. To go back to stock, write the backed-up `7` and `130` again.
- **Do not use weapons with [Weapons.dat - Behavior](reference.md#eud-656670) `5`.** Weapons such as the Infested Terran suicide (`54`) and Scarab (`82`) are detonated by the bullet creator at the Medic's feet. When switching weapons, filter out Behavior `5` and use only the allow-list (`27`, `28`, `30`, `46`, `57`).
- **Each weapon has different anti-air and splash traits.** The two Shock Cannons are ground-only, so they deal 0 damage to air targets. Their radial splash spares the casting Medic but hits other friendlies within 40px. For anti-air fire or fights where friendlies are close, use the Yamato Gun.
- **Do not force order 10 onto a Medic with triggers.** Normal play is safe, but forcing [Attack Unit (Normal)](reference.md#dat-orders-10) sends it to the undeclared air attack entry and leaves a rock.
- **One command after the barrage, and the air-threat flag.** Right after the 41-frame barrage, one move or stop command is needed before it returns to auto-healing. While Air Weapon is not `130`, enemy air units treat the Medic as an armed threat, and the Medic no longer flees automatically when hit from the air.
