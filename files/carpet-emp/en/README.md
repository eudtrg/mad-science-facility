# EMP That Bursts All Along Its Flight Path

## What the video shows
A Science Vessel (EMP), a Queen (Ensnare) and a Mutalisk (Glave Wurm) on the north deck fire across the space void toward the south deck. Along each lane stand unarmed P2 targets: Archons on the north deck, Scouts over the void and Archons on the south deck.

- First scene (`[1/2]`): Stock behavior hits only the target where the shot lands on the south side.
- Second scene (`[2/2]`): Along the path of the same three shots, a line of fire columns rises over the decks, breaks off over the void and resumes on the south deck. The north Archons, the Scouts over the void and the south Archons all take EMP, Ensnare and damage.

## Concepts
```
 Bullet image (EMP 554 · Ensnare 516 · Glave Wurm 511)
   Images.dat - Use Full Iscript = 0     ← first
   Images.dat - Iscript ID      = 395    ← the stock Lurker spine bullet script
        │ every 2 frames in flight
        ├─▶ ② grdsprol 511 ── trail only over walkable ground (→ fire column 332)
        └─▶ ② dogrddamage  ── weapon effect at the current spot with no terrain check, bullet survives
                  │
                  ▼ by effect type
 ③ 2·3·5·8·10·24    → burst at the bullet's current position, carpeting the path
    11·12·13·17·22  → use only the final target coordinate, no carpet
```

### ① Script 395 — bursts every 2 frames in flight
→ Concept card: [Images and iscript](concepts/iscript.md)
- Script 395 belongs to the stock Lurker spine bullet. Its `Init` (anim 0) starts flight with `sigorder 1` after 1 frame, then repeats `grdsprol 511` and `dogrddamage` every 2 frames forever.
- When the bullet reaches its target or its lifetime runs out, the engine moves it to state 5 and `Death` (anim 1). It leaves a final explosion and child image 530 (ends after 20 frames), and releases the bullet slot normally.
- Before setting the bullet image's [Images.dat - Iscript ID](reference.md#eud-66ec48) to `395`, write `0` to [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) first. The stock bullet images 554 (EMP), 516 (Ensnare) and 511 (Glave Wurm) all have `1`, but script 395 declares only anims 0, 1 and 2 (bounce anim 13 is missing, and 14 points into the middle of a command). With `0`, the engine blocks every animation change other than `Init` and `Death`, so bounce and flight state changes do not leave a rock or corrupt the script.
- Find the bullet image through the weapon's [Weapons.dat - Graphics](reference.md#eud-656ca8) → [Flingy.dat - Sprite](reference.md#eud-6ca318) → [Sprites.dat - Image](reference.md#eud-666160). Only weapons with a flying bullet behavior (`0`, `1`, `7`, `8`, `9`) are accepted.

```eps
function resolveSafeBulletImage(w) {
    if (w >= 130 || w == 109) return 0xFFFF;              // exclude the Lurker weapon
    const beh = bread(WEP_BEHAVIOR + w);
    if (beh != 0 && beh != 1 && beh != 7 && beh != 8 && beh != 9) return 0xFFFF;
    const fid = dwread(WEP_FLINGY + w * 4);               // weapon → flingy
    if (fid == 0 || fid > 208) return 0xFFFF;
    const sp = wread(FLINGY_SPRITE + fid * 2);            // flingy → sprite
    if (sp > 516) return 0xFFFF;
    const img = wread(SPRITES_IMG + sp * 2);              // sprite → image
    if (img == 0 || img > 998 || img == 523) return 0xFFFF; // exclude shared images
    return img;
}
```

### ② Two commands with separate terrain checks — fire only on ground, effects anywhere
- `grdsprol 511` creates the sprite 511 trail only when the bullet's current position passes the map edge check, the walkable bits of the tile and 8×8 minitile, and the terrain outline collision check.
- `dogrddamage` shares its entry point with the normal bullet damage command `domissiledmg`; it does no terrain check and does not destroy the bullet.
- So over the space void or water only the fire columns stop, while EMP, Ensnare (including its cloud, sprite 364) and splash keep bursting and still hit air units over the void.
- Choose the trail's look by setting sprite 511's [Sprites.dat - Image](reference.md#eud-666160) to `332` (fire column).

### ③ Effects that carpet the path — the six that read the bullet's current position
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)
- Where explosions are dispatched, only six values of [Weapons.dat - Effect](reference.md#eud-6566f8) read the bullet's current position: `2`, `3`, `5`, `8`, `10` and `24`. Except for the Lurker weapon (`109`), they skip the hit-once rule and strike again every 2 frames.
- `11` (Plague), `12` (Stasis Field), `13` (Dark Swarm), `17` (Disruption Web) and `22` (Maelstrom) use only the fixed final target coordinate, so they do not carpet.
- EMP (weapon `33`) and Ensnare (weapon `58`) are area effects already, so changing the script is enough. For single-target weapons like the Glave Wurm (weapon `48`), switch the effect to `3` (Splash (Enemy)) and give it [Weapons.dat - Splash Inner Radius](reference.md#eud-656888) `24`, [Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8) `40`, [Weapons.dat - Splash Outer Radius](reference.md#eud-657780) `56` (4 or more) and [Weapons.dat - Damage Amount](reference.md#eud-656eb0) `15`. That damage lands again every 2 frames.
- If the shooter or target dies mid-flight, the engine clears the shooter pointer to 0 and keeps the target's last coordinate, so all three handlers finish the flight without crashing.

```eps
function enableCarpetSplashWeapon(w, expType, dmg, inR, midR, outR) {
    const img = resolveSafeBulletImage(w);
    if (img == 0xFFFF || isSafeCarpetExplosion(expType) == 0) return 0; // only 2, 3, 5, 8, 10, 24
    bwrite(IMAGES_FULL_ISC + img, 0);                 // turn full iscript off first
    dwwrite(IMAGES_ISCRIPT + img * 4, 395);           // 2-frame carpet loop
    bwrite(WEP_EXPLOSION + w, expType);
    wwrite(WEP_INNER_SPL + w * 2, inR);
    wwrite(WEP_MID_SPL + w * 2, midR);
    wwrite(WEP_OUTER_SPL + w * 2, outR);
    wwrite(WEP_DAMAGE + w * 2, dmg);
    return 1;
}
```

## Caveats
- **The changed tables apply to every player and to every weapon sharing the image.** Image 516 is shared by three Queen spells (Parasite `56`, Spawn Broodlings `57`, Ensnare `58`), so casting Parasite or Spawn Broodlings while this is on bursts on the first 2-frame tick and leaves a trail too. Image 511 is shared by the Mutalisk (`48`) and Kukulza (Mutalisk) (`49`), and 554 belongs only to the Science Vessel's EMP (`33`). Setting sprite 511 to `332` also turns every player's Lurker spine ground graphic into fire columns (Lurker damage is unchanged). Every write is to a synced global table with no local branching, so it works in multiplayer as is.
- **Allies get hit too.** EMP sets shields and energy to 0 on every friendly unit and building except the shooter, subunits and units in Stasis, and kills friendly hallucinations. Ensnare slows friendly non-building units other than the shooter. Splash (Enemy) only exempts the shooter's own non-target units, so other players' allied units are hit.
- **Attach 395 only to bullet images.** Outside bullet updates the active bullet pointer is 0, so attaching it to a unit image or a non-bullet shared image (image 0 used by melee weapons, Dragoon image 523 shared with non-bullet sprite 369) crashes the game immediately.
- **Block unusable effects.** `19`, `20`, `23` and 25 and up crash immediately with an error, and `13` (Dark Swarm) and `17` (Disruption Web) spawn a flood of units every 2 frames. `7` (Spawn Broodlings) kills the target and spawns two Broodlings on the first tick, then does not trigger again on the dying target, so no more appear.
- **Follow the on and off order.** To turn on, write `0` to Use Full Iscript first, then change Iscript ID. To turn off, restore the weapon values first; once every weapon using the same image has been released, restore Iscript ID and then Use Full Iscript, and restore the trail look last. Use only images that end on their own for the trail (`332` fire, `961` stock spines and so on).
