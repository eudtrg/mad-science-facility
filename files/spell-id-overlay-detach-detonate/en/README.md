# Spell Overlays You Can Strip or Detonate

## What the video shows
Three units each on the left (control) and right: a Marine, a Zealot and a Dragoon, all carrying three overlays: Defensive Matrix, Lockdown and Ensnare. The three on the right patrol slowly.

- `[J]`: only the Defensive Matrix disappears from the right three. HP stays the same.
- `[K]`: the right three's Lockdown overlays blow up as Protoss plasma, Terran fire and a small explosion respectively. The units stay alive and unharmed.
- `[L]`: Ensnare is stripped too, leaving the right side clean; pressing it again re-attaches all three layers. The left side keeps its three layers throughout.

## Concepts
```
 ① Attach overlays     ── attach spell images through the one-frame infestation path
        │                 for detonation, load an explosion script into that image's iscript during that tick
        ▼ whenever you want
 ② One-frame expiry    ── spell cycle counter 7 + that spell's timer 1 → its expiry handler runs next frame
        │
        ├─ ③ Strip ×3      ── Matrix, Ensnare, Acid: remove the first overlay in that image range immediately
        └─ ④ Detonate ×2   ── Lockdown, Maelstrom: switch that overlay to its Death animation
```

### ① Attach overlays — attach through infestation, load the explosion
→ Concept card: [Temporary unit type swap](concepts/type-swap.md), [Current order](concepts/current-order.md)

This uses the infestation order path that attaches a stock image to a live mobile unit in one frame.
- Write the target's original type to the Command Center cell of [Units.dat - Infestation Unit](reference.md#eud-664980), the image to attach to the original type's [Units.dat - Construction Animation](reference.md#eud-6610b0), and `0` to that image's [Images.dat - Use Full Iscript](reference.md#eud-66d4d8).
- Briefly change the target's [Unit Type](reference.md#cunit-64) to `106` (Command Center), lower its [HP](reference.md#cunit-08) below half of the Command Center's [Units.dat - Max HP](reference.md#eud-662350), and set the hallucination bit in [Status Flags](reference.md#cunit-dc). Set [Order Target Unit](reference.md#cunit-5c) to itself, [Main Order State](reference.md#cunit-4e) `2`, [Remaining Build Time](reference.md#cunit-ac) `0`, [Order Queue Timer](reference.md#cunit-85) `0`, and write `15` ([Building Is Being Infested](reference.md#dat-orders-15)) to [Main Order ID](reference.md#cunit-4d). At the start of the next frame, restore the tables, HP and hallucination bit.
- For stripping, attach `371` (Defensive Matrix), `384` (Ensnare) or `986` (Acid Spore) as they are.
- For detonation, during the one tick you attach `361` (Lockdown) or `982` (Maelstrom), switch that image's [Images.dat - Iscript ID](reference.md#eud-66ec48) to one of the explosion scripts `160` (plasma), `207` (fire) or `131` (small explosion), and restore it next frame. The attached overlay keeps the loaded script.

```eps
// 0x66EC48: global Images.dat - Iscript ID table, 4 bytes per image
function armDetonateOverlay(u, slotImg, boomScr) {  // e.g. 361 (Lockdown) + 160 (plasma)
    const origScr = dwread(0x66EC48 + slotImg * 4);
    dwwrite(0x66EC48 + slotImg * 4, boomScr);       // load the explosion script for one tick
    attachOverlay(u, slotImg);                      // attach via the one-frame infestation path
    armImg = slotImg;
    armOrigScr = origScr;                           // finishArmOverlay() restores it next frame
}
```

### ② One-frame expiry — spell timers run before orders
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)

A unit's per-frame update processes spell timers before the main order and the disable checks.
- Set [Cycle Counter](reference.md#cunit-122) to `7` and the spell's timer to `1`; next frame the counter reaches `8` and the expiry handler runs. The timer goes from `1` to `0`, and that frame's order passes through as usual.
- For Defensive Matrix, clear [Matrix Damage Absorption](reference.md#cunit-112) to `0`, then write `1` to [Matrix Timer](reference.md#cunit-114).
- For Ensnare write `1` to [Ensnare Timer](reference.md#cunit-116), for Lockdown to [Lockdown Timer](reference.md#cunit-117), for Maelstrom to [Maelstrom Timer](reference.md#cunit-124).
- For Acid Spore write `0x0101` (count 1, first timer 1) to the 2 bytes of [Acid Spore Count](reference.md#cunit-126).

```eps
function detachDMatrix(u) {                         // ③ strip
    if (canControlSpellOverlay(u, 371, 376) == 0) return 0;
    if (bread(u + 0x114) != 0) return 0;            // skip if a real Matrix is on
    wwrite(u + 0x112, 0);                           // Matrix Damage Absorption = 0
    bwrite(u + 0x114, 1);                           // Matrix Timer = 1
    bwrite(u + 0x122, 7);                           // Cycle Counter = 7: expires next frame
    return 1;
}
function detonateLock(u) {                          // ④ detonate
    if (canControlSpellOverlay(u, 361, 363) == 0) return 0;
    if (bread(u + 0x117) != 0) return 0;
    bwrite(u + 0x117, 1);                           // Lockdown Timer = 1
    bwrite(u + 0x122, 7);
    return 1;
}
```

### ③ Strip ×3 — removed at once, no damage
The expiry handlers for Defensive Matrix, Ensnare and Acid Spore search the sprite's image list for the first overlay in their image ID range and remove it immediately, without a death animation, returning it to the pool.
- Defensive Matrix handles the two ranges `371`-`373` and `374`-`376` separately, removing the first one in each, so up to 2 images.
- Ensnare removes the first one in `384`-`386`, Acid Spore the first one in `986`-`997`.
- No damage, no stun, and the unit stays selected.

### ④ Detonate ×2 — switch to the Death animation
→ Concept card: [Images and iscript](concepts/iscript.md)

The expiry handlers for Lockdown (`361`-`363`) and Maelstrom (`982`-`984`) leave the invincibility bit alone and only tell the overlay to switch to `Death` (animation 1).
- Use Full Iscript was set to `0` at attach time to prevent rocks (left by calling a missing animation) while moving or attacking, but animation switching always allows `Init` (0) and `Death` (1).
- So the Death of the explosion script loaded in ① plays on top of the still-living unit (`160` and `131` with sound, `207` silent) and ends with `end`, leaving nothing behind.

## Caveats
- **Do not use it when the unit's own main image is in that range.** If the [Sprites.dat - Image](reference.md#eud-666160) found from the [Sprite ID](reference.md#csprite-08) of the unit's [Sprite](reference.md#cunit-0c) falls within the spell image range being handled, the main image is removed and the game crashes. Use it only on overlays attached through the infestation path.
- **The tables changed are shared by all players.** The loading Iscript ID and the infestation path's Infestation Unit, Construction Animation and Use Full Iscript apply map-wide for that one frame. If another Ghost or Dark Archon lands Lockdown or Maelstrom in that frame, the swapped script can be used.
- **Do not use it on units with the real spell active.** Touching the same channel ends the real spell early. Use it only while that spell's timer is `0`. For Acid Spore, only when the count and all timers, including [Acid Spore Timer 2/9](reference.md#cunit-128) and [Acid Spore Timer 6/9](reference.md#cunit-12c), are `0`.
- **The two detonation channels can hitch movement for one frame and delay the next order.** Detonation runs after movement and writes `15` to [Order Queue Timer](reference.md#cunit-85), so the next turn of orders that run every 9 frames, such as attacking, can come up to 15 frames late, and any turret returns to its default idle order. Stasis (removes invincibility as a side effect), Irradiate and Plague (one tick of damage) are not used this way.
- **Use only explosion scripts `160`, `207` and `131`.** They have no `imgul`, and the explosion images they spawn end with `end`. Pick attach targets with the same rules as the infestation path (exclude Vultures, Carriers, Reavers, turret subunits, units in production, and disabled states such as [Stasis Timer](reference.md#cunit-119)); right after attaching, the target switches to [Units.dat - Idle Order](reference.md#eud-664898).
