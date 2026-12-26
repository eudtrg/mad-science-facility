# Units Whose Shadow Fires a Second Shot

## What the video shows
A stock Marine on the left and a Marine created with this technique on the right. Weapon and attack interval are the same; the on-screen text shows each one's damage dealt and the target's health.

- Each fires at its own 120-HP ground target (a Vulture). The right Marine fires two shots per attack and kills its target with 120 damage while the left one deals 60.
- After walking forward, each fires at its own 120-HP air target (a Wraith). The right one kills it with 120 damage while the left one deals 48.
- The right Marine's shadow is not visible, and no extra unit is created.

## Concepts
```
 ① Table swap before spawn ── shadow image: full iscript on · hidden drawing · iscript 155
        │                     → CreateUnit → restore the original values in the same tick
        ▼
 ② Copied at creation      ── the moment the shadow image is made, the three values are copied into it and stay
        │
        ▼ on attack
 ③ The shadow attacks too  ── the attack animation is sent to every image on the sprite
                              the shadow's attackwith 1 fires one more ground-weapon shot
```

### ① Table swap before spawn — change three entries and restore in the same tick
→ Concept card: [Images and iscript](concepts/iscript.md)

With `shadowImg` as the unit type's shadow image number, change three entries right before `CreateUnit`.
- [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) `1`: lets the shadow receive attack animation requests.
- [Images.dat - Drawing Function](reference.md#eud-669e28) `3`: hides the shadow. On maps with cloaking fields, use `8`.
- [Images.dat - Iscript ID](reference.md#eud-66ec48) `155`: the interceptor script, which has `attackwith 1` in its ground and air attack entries.
- In the same window, also set image `117`'s [Images.dat - Drawing Function](reference.md#eud-669e28) to hidden (see ③).

Then, whether the unit was created or not, restore all four values in the same tick. Safe hosts' shadow images are Marine `240`, Dragoon `123`, Mutalisk `39` and Guardian `26`. The table edits and the creation finish within one synced tick, and non-building combat units do not go through the local fog-ghost initialization, so multiplayer games do not desync.

```eps
// Read shadowImg's original values into the bak* variables beforehand
bwrite(0x66D4D8 + shadowImg, 1);            // Use Full Iscript
bwrite(0x669E28 + shadowImg, 3);            // Drawing Function: hidden
dwwrite(0x66EC48 + shadowImg * 4, 155);     // Iscript ID: interceptor
bwrite(0x669E28 + 117, 3);                  // hide child shadow 117 too
CreateUnit(1, "Terran Marine", $L("Location 1"), P1);
bwrite(0x66D4D8 + shadowImg, bakFull);      // restore in the same tick even on failure
bwrite(0x669E28 + shadowImg, bakDraw);
dwwrite(0x66EC48 + shadowImg * 4, bakIscript);
bwrite(0x669E28 + 117, bakChildDraw);
```

### ② Copied at creation — once set, the image never reads the table again
When a unit is created, the `imgul` in its main image's init script makes the shadow image. At that moment the three table values are copied into that one image's [flags](reference.md#cimage-0c) (bit `0x10`), [draw_mode](reference.md#cimage-0a) and [iscript_header](reference.md#cimage-10).
- After that, each frame reads only the values copied into the image and never looks at the table again. So even with the table restored in the same tick, only the new unit's shadow keeps the changed values.
- Units of the same type created afterwards stay stock.
- The init of `iscript 155` runs `imgul(117, 0, 42)`, attaching the interceptor shadow (`117`) 42 pixels below. It is also made within the same creation tick, so 117's drawing function must be hidden in the same window or a ghost stays on the ground.

### ③ The shadow attacks too — attackwith 1 fires one more shot
When an attack starts, the engine sends the ground or air attack animation to every image on the unit's sprite (the list linked from [Image Tail](reference.md#csprite-20)) at once. Normally the shadow's full-iscript flag is off, so it ignores this.
- With the flag on and script 155 set, the shadow also runs `wait 1; attackwith 1; gotorepeatattk`.
- `attackwith 1` creates one more bullet with the owner's [Units.dat - Ground Weapon](reference.md#eud-6636b8). It double-hits without creating an extra unit or sprite.
- On a Marine's first shot the shadow fires 2 frames before the body; after that both shots go out on the same frame.
- On death, the body, the shadow (155), the child shadow (117) and the death explosion overlay (213, 18 frames) all finish with `end`, so image and unit slots are reclaimed without leaking.

## Caveats
- **Always restore in the same tick.** The three entries are global tables shared by every player and every unit using that image. Restore them even if `CreateUnit` fails; if you miss it, every player's units of that type created afterwards, and every interceptor shadow, are changed.
- **Never use it on image 117.** Script 155's init creates 117, so giving 117 script 155 recurses forever and crashes at once. Also block numbers 999 and above.
- **Use only ranged, non-building, non-caster units.** Script 155 only has walking (`Walking`, `WalkingToIdle`), ground and air attacks, and death. Casting (`CastSpell`), mine laying (`SpecialState1`), burrowing (`Burrow`) and building or landing (`AlmostBuilt`, `Landing`) are empty entries that leave a rock; lift-off (`LiftOff`) and warp-in (`WarpIn`) read outside the script and crash; and harvesting (`IsWorking`) self-destructs at once. Melee units (Zealot, Zergling, Ultralisk) have no ground-weapon projectile graphic, so no extra shot comes out. Air-only attackers with no ground weapon, such as Valkyries, Corsairs and Devourers (ground weapon 130), leave a permanent rock projectile on every attack; once the 100 bullet slots fill up, no new bullets appear anywhere on the map, so filter them out before creation. Wraiths and Scouts fire their ground weapon even when hitting air. Tank and Goliath turrets, Dark Templar, Archons and Carriers have no attached shadow and cannot use it.
- **The unit has no visible shadow, and the two shots are resolved separately.** Armor applies to each shot, and when it dies in combat a small explosion image and sound play once.
- **On maps with cloaking fields, use drawing function 8.** With the default `3`, the engine overwrites the drawing function when cloaking toggles, as with an Arbiter's field, and the shadow shows again. `8` is not re-evaluated.
