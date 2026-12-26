# A Pylon Power Field That Follows Units

## What the video shows
A stock Pylon sits at the top. Below it, a Zealot (left), a High Templar (middle) and a Dragoon (right) each carry a 504×308-pixel round power field on their body.

- The Zealot patrols with a 50% translucent cyan field, the Dragoon with a black eclipse shadow field.
- For the High Templar, `[J]` makes a cyan field fade out smoothly over 48 frames and clean itself up. `[K]` attaches a 100% bright cyan field, same as stock, for comparison.
- The Pylon's stock power field at the top stays unchanged throughout.

## Concepts
```
 ① Four drawing-function bytes ── write the drawing function of power field images 584-587 in one 4-byte write
        │
        ▼ same frame
 ② One-frame overlay            ── attach only image 584 through the infestation order path; iscript assembles the other 3
        │                          at the start of the next frame, restore the 4 bytes and the tables
        ▼ every draw
 ③ Power field shader hijack    ── 584-587 get the power field shader first; the drawing function only sets alpha
 ④ Eclipse shadow               ── only drawing function 10 switches the shader again, to shadow
```

### ① Four drawing-function bytes — one 4-byte write sets all four quadrants
The Pylon power field is made of four images (quadrants), `584`-`587`, and their four [Images.dat - Drawing Function](reference.md#eud-669e28) cells sit side by side at the 4-byte aligned address `0x66A070`.
- Write the same mode value, within the valid range (`0`-`17`), to all four bytes at once. Four values are used: `0x11111111` (17), `0x06060606` (6), `0x09090909` (9, stock) and `0x0A0A0A0A` (10).
- At the very start of the next frame's triggers, restore the stock `0x09090909`. The four images already created keep the mode they received at creation.

```eps
// The four cells for 584-587 in the global Images.dat - Drawing Function table (0x66A070)
function spawnPsiField(u, mode4) {        // mode4 e.g. 0x06060606
    savedDraw4 = dwread(0x66A070);
    dwwrite(0x66A070, mode4);             // all four quadrant modes at once
    attachOverlay(u, 584);                // ② one-frame overlay
}
function finishPsiField() {               // start of next frame's triggers
    finishAttachOverlay();
    dwwrite(0x66A070, savedDraw4);        // back to stock 0x09090909
}
```

### ② One-frame overlay — attach image 584 and the four pieces assemble themselves
→ Concept card: [Temporary unit type swap](concepts/type-swap.md) · [Current order](concepts/current-order.md)

This borrows the infestation order path that attaches a stock image to a live mobile unit in one frame.
- Write the target's original type to the Command Center cell of [Units.dat - Infestation Unit](reference.md#eud-664980), and `584` to that original type's [Units.dat - Construction Animation](reference.md#eud-6610b0). Set image `584`'s [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `0` so no rock appears while the unit moves or turns.
- Change the target's [Unit Type](reference.md#cunit-64) to `106` (Command Center), and if its [HP](reference.md#cunit-08) is above half of the Command Center's [Units.dat - Max HP](reference.md#eud-662350), lower it briefly. Set the hallucination bit `0x40000000` in [Status Flags](reference.md#cunit-dc) so supply, score and unit count tallies skip it.
- Set [Order Target Unit](reference.md#cunit-5c) to the unit itself, [Main Order State](reference.md#cunit-4e) to `2`, [Remaining Build Time](reference.md#cunit-ac) to `0` and [Order Queue Timer](reference.md#cunit-85) to `0`, then write `15` ([Building Is Being Infested](reference.md#dat-orders-15)) to [Main Order ID](reference.md#cunit-4d).
- Infestation completion turns the type back and attaches `584` on top of the body. That image's init script (Script 333) attaches `586`, `585` and `587` in place in the same frame, so all four carry the mode from ① and form a 504×308-pixel round field.
- At the start of the next frame, restore the four drawing-function bytes, the three table cells, the HP and the hallucination bit.

```eps
// Core of attachOverlay(u, 584) (uid = original type, dc = original Status Flags)
wwrite(0x664980, uid);                // Command Center cell of the global Infestation Unit table
dwwrite(0x6610B0 + uid * 4, imgId);   // original type's cell of the global Construction Animation table = 584
bwrite(0x66D4D8 + imgId, 0);          // cell 584 of the global Use Full Iscript table = 0
wwrite(u + 0x64, 106);                // Unit Type: Command Center
dwwrite(u + 0xDC, dc | 0x40000000);   // Status Flags: hallucination bit
dwwrite(u + 0x5C, u);                 // Order Target Unit: itself
wwrite(u + 0xAC, 0);                  // Remaining Build Time
bwrite(u + 0x4E, 2);                  // Main Order State
bwrite(u + 0x85, 0);                  // Order Queue Timer
bwrite(u + 0x4D, 15);                 // Building Is Being Infested
```

### ③ Power field shader hijack — the drawing function only sets alpha
→ Concept card: [Images and iscript](concepts/iscript.md)

When the image ID is `584`-`587`, the renderer first overwrites the draw callback with the power field shader (texture × multiply color, output directly), regardless of the drawing function value or the HD/SD setting. The drawing function switch that runs afterwards does not change the callback and only sets the multiply color's alpha, which gives combinations no other stock image produces.
- `17` (originally the pure white warp flash): instead of a white silhouette, the original cyan texture fades smoothly over 48 frames, then the death sequence (`wait 1; end`) removes all four on its own.
- `6`: a 50% translucent cyan field that stays.
- `9` (stock): 100% bright cyan.
- `12`: fully transparent and invisible in HD, and drawn opaque in SD.

### ④ Eclipse shadow — only drawing function 10 switches the shader again
Of all the drawing function branches, only `10` (shadow) overwrites the hijacked power field shader with the shadow shader. The same 504×308-pixel outline becomes a huge black shadow field.

## Caveats
- **The tables used are shared by all players.** The four drawing-function bytes, Infestation Unit, Construction Animation and Use Full Iscript are map-wide. They are restored at the very start of the next frame, so stock Pylon fields are unaffected, but a new Pylon finishing during that one attach frame can copy the temporary mode. Attach to one unit per frame.
- **Do not use the cloaking drawing functions `2`, `4`, `5` and `7`.** When they end they alter the unit's cloak bits or crash the game.
- **Use mode `17` only as an overlay on a live unit.** When its 48 frames end it sets bit 0 of the owner unit's order signal (`sigorder 1`), so never put it on a non-unit sprite. Also skip units running an order that waits for that signal: [Script (Spider Mine)](reference.md#dat-orders-20), [Building Is Constructed (Protoss)](reference.md#dat-orders-48), [Move&Attack (Scarab)](reference.md#dat-orders-65), [Siege Mode](reference.md#dat-orders-98), [Tank Mode](reference.md#dat-orders-99), [Attack (Nuke)](reference.md#dat-orders-125), [Attack Unit (Infested Terran)](reference.md#dat-orders-134), [Attack Ground (Infested Terran)](reference.md#dat-orders-135), [Open Door](reference.md#dat-orders-168), [Close Door](reference.md#dat-orders-169), [Stop (Trap)](reference.md#dat-orders-170), [Attack (Trap)](reference.md#dat-orders-171), [Warp In (Unused)](reference.md#dat-orders-174), [Use Ability (Heal)](reference.md#dat-orders-176), [Hold Position&Heal (Medic)](reference.md#dat-orders-178).
- **Filter out units that must not get the overlay.** Skip Vultures, Carriers and Reavers, which use the [Vulture - Spider Mines](reference.md#cunit-c0) cell for mines or hangar lists; turret subunits (bit `0x10` of [Units.dat - Advanced Flags](reference.md#eud-664080)); landed buildings and loaded units; units with [Build Queue 1](reference.md#cunit-98) in progress; units with [Lockdown Timer](reference.md#cunit-117), [Stasis Timer](reference.md#cunit-119) or [Maelstrom Timer](reference.md#cunit-124) running; and units that are dying or upgrading. Right after attaching, the target switches to [Units.dat - Idle Order](reference.md#eud-664898), so give commands afterwards.
- **HD and SD can look different in brightness.** `17`, `6`, `9` and `10` take the same shader hijack and auto-cleanup path in both HD and SD, but HD textures and SD palette graphics differ in brightness. Do not use `12` as a ground effect because it is invisible in HD. Either way, game sync is unaffected.
