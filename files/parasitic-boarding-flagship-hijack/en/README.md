# Dark Templar Boarding and Hijacking a Flagship

## What the video shows
There is one P1 Dark Templar, two P2 flagships (HP 450/500 on the left, HP 200/500 on the right) and a P2 Marine escort. The Dark Templar's command card has an Infest button.

- The left flagship, with more than half its HP, does not accept Infest. The Dark Templar runs to the right flagship, goes inside and disappears.
- The flagship turns into a P1 flagship covered in Zerg tentacles on the spot, fills up to 500 HP and starts firing lasers at its former Marine escort. Shortly after, the Dark Templar comes back out of the flagship alive.
- `[J]` is round 2, dropping the remaining flagship to 40% HP and setting up a new escort; `[K]` switches both flagships between 40% and 90% HP.

## Concepts
```
 Dark Templar card ── points at the first 6 slots of the Queen's button array (6th is Infest)
        │ target a flagship under 50% HP
        ▼
 ① Approach and board ── Use Ability (Infest 1) → Infest (Queen)
        │                 do not check the caster type · the caster limit is one requirement line
        ▼
 ② Target check       ── completed? unit 106? HP < 50% of max HP?
        │                 does not ask whether it is a building or airborne
        ▼
 ③ Conversion         ── type becomes 130, owner becomes the caster's side · sprite stays
        │                 tentacle overlay, HP, weapons and init order come from slot 130
        ▼
 ④ After 60 frames    ── brings the Dark Templar back out at a free spot nearby
```

### ① Buttons and requirements — gives the Queen's Infest to the Dark Templar
→ Concept card: [Command card](concepts/button-set.md) · [Requirement table](concepts/unit-reqs.md)

The Infest approach order [Use Ability (Infest 1)](reference.md#dat-orders-27) and boarding order [Infest (Queen)](reference.md#dat-orders-29) do not check whether the caster is a Queen and play no cast animation. The Queen limit is just one requirement line: `current unit is Queen (45) or current unit is Matriarch (49)`.
- In the tech 12 (Infestation) entry of [Tech Use Req Data](reference.md#eud-514a48) and the order 27, 28 ([Use Ability (Infest 2)](reference.md#dat-orders-28)) and 29 entries of [Order Req Data](reference.md#eud-514cf8), change that line's final `49` to `61` (Dark Templar). Do not hard-code positions; scan the table for the `0xFF02 45 0xFF01 0xFF02 49` pattern and patch it. This passes both the button visibility condition and command validation.
- Change the Dark Templar's (61) [s_button Offset](reference.md#eud-5187e8) line to button count `6` and the Queen's button array. The first 5 slots (Move, Stop, Attack, Patrol, Hold Position) stay and Infest is added as the 6th. The flagship (106) and hijacked flagship (130) use the first 5 slots of the Battlecruiser array. Afterwards, write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw the current card.
- Write `1` to the `player × 24 + 12` cell of both [SC Technologies Available (0-23)](reference.md#game-dd34) and [SC Technologies Researched (0-23)](reference.md#game-de54) for the player who will use Infest.

```eps
// Requirement [head, current unit=Queen, or, current unit=Matriarch]: last cell → Dark Templar
for (var p = start; p < end; p += 2) {
    if (wread(p) == head && wread(p + 2) == 0xFF02 && wread(p + 4) == 45
        && wread(p + 6) == 0xFF01 && wread(p + 8) == 0xFF02) {
        const w = wread(p + 10);
        if (w == 49 || w == 61) { wwrite(p + 10, 61); return p + 10; }
    }
}
```

### ② Building the flagship — turns the Infest target slot into a flying unit
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

The Infest target check only looks at whether the target is completed, whether its type is 106 (Command Center), and whether its current HP is below 50% of [Units.dat - Max HP](reference.md#eud-662350) [106]. It does not ask whether it is a building or airborne.
- Set slot 106's Max HP to `128000` (500), and [Units.dat - Graphics (Flingy ID)](reference.md#eud-6644f8) and [Units.dat - Elevation Level](reference.md#eud-663150) to the Battlecruiser values (`70`, `16`).
- In [Units.dat - Advanced Flags](reference.md#eud-664080), clear the building, flying building, resource depot and produces-units bits and set `0x4` (air). Type 106 now spawns as a flying flagship that looks like a Battlecruiser.
- With 500 max HP, 450 rejects Infest and 200 passes.

### ③ Conversion — only type and owner change, the hull stays
→ Concept card: [Current order](concepts/current-order.md)

When the Dark Templar reaches the flagship, the boarding order hides the Dark Templar and gives the flagship [Building Is Being Infested](reference.md#dat-orders-15). This order sets a counter to `3` and converts on its fourth pass.
- Conversion reads the new type from [Units.dat - Infestation Unit](reference.md#eud-664980), changes [Unit Type](reference.md#cunit-64), and hands the unit to the caster's player. This 2-byte table starts at unit 106, so write `130` to its first entry.
- The sprite is not replaced, so the Battlecruiser hull stays. The image `101` (infestation tentacles) from [Units.dat - Construction Animation](reference.md#eud-6610b0) [130] attaches as a child overlay, and [HP](reference.md#cunit-08) fills to Max HP [130], `128000`.
- After conversion it enters slot 130's init order and fires at enemies right away with slot 130's weapons. So copy the Battlecruiser values into slot 130: [Units.dat - Ground Weapon](reference.md#eud-6636b8) and [Units.dat - Air Weapon](reference.md#eud-6616e0) (lasers), [Units.dat - Max Hits (Ground)](reference.md#eud-6645e0) and [Units.dat - Max Hits (Air)](reference.md#eud-65fc18), flingy, elevation, [Units.dat - Computer Init Action](reference.md#eud-662ea0), [Units.dat - Human Init Action](reference.md#eud-662268), [Units.dat - Idle Order](reference.md#eud-664898), [Units.dat - Attack Unit Order](reference.md#eud-663320), [Units.dat - Attack Move Order](reference.md#eud-663a50), [Units.dat - Seek Range](reference.md#eud-662db8), [Units.dat - Sight Range](reference.md#eud-663238) and [Units.dat - Right-click Action](reference.md#eud-662098).
- For slot 130's Advanced Flags, clear the building and flying building bits and set `0x4` (air), `0x08000000` (battle reactions) and `0x10000000` (full auto-attack).

```eps
// Turn the Infested Command Center (130) slot into a laser-armed flying flagship
dwwrite(UNITS_OVERLAY + 130 * 4, 101);       // Construction Animation: tentacle overlay
dwwrite(UNITS_MAXHP   + 130 * 4, 128000);    // Max HP 500
const f = UNITS_FLAGS + 130 * 4;
dwwrite(f, (dwread(f) & 0xFFFFFFDE) | 0x4 | 0x08000000 | 0x10000000);
bwrite(UNITS_GND_WPN + 130, bread(UNITS_GND_WPN + 12)); // copy Battlecruiser (12) values
bwrite(UNITS_AIR_WPN + 130, bread(UNITS_AIR_WPN + 12));
bwrite(UNITS_AI_HUMAN + 130, bread(UNITS_AI_HUMAN + 12));
```

### ④ After 60 frames — the Dark Templar comes out alive
The boarding order counts down a wait timer of 60, then looks for a free spot around the caster, brings the Dark Templar back out visible and sends it back to idle. The Dark Templar does not die inside the flagship and returns to the side that took the ship.

## Caveats
- **Slots 106 and 130 are every player's Command Center slots.** Every Command Center created after initialization becomes a flying flagship that cannot build, produce or take resource returns, and Infested Command Centers become laser-armed flying units too. This cannot go as-is into a map that uses Command Centers as normal buildings.
- **The Dark Templar card is also shared by the whole map.** Every Dark Templar gets the Infest button, and in exchange the Archon merge button from the original card disappears. Only the chosen player gets the Infestation tech.
- **Initialize before creating flagships and Dark Templars.** Flags, flingy and elevation are read when a unit spawns, so Command Centers created earlier stay buildings.
- **No rock appears.** Conversion skips the work-end animation for units that had no ground building bit at spawn, the tentacle overlay does not use the full iscript so it gets no attack animation, and the Battlecruiser hull iscript has both ground and air attack animations.
- **Plan placement around range.** Right after conversion, the hijacked flagship also fires at enemy air units in range. Keep flagships that should reject Infest outside laser range. The collision box stays Command Center size, so the effective range reaches farther than the hull.
