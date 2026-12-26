# Stim Packs for Any Unit

## What the video shows
- `[J]`: A mixed 12-unit squad with a hallucinated Zealot as its lead is selected, and one click on the slot-6 Stim Packs button stims the other 11 real units at once. The Overlord's movement speed jumps 4×, and the Battlecruiser's attack interval halves.
- `[K]`: Of the top and bottom Photon Cannons, the stimmed bottom one fires twice as fast (22 → 11 frames). Its shields stay full and only hit points drop by 10 per use; at 10 HP the button stops working.
- `[L]`: With Stim Packs research off, clicking does nothing; with it on, the Overlord's speed jumps from 213 to 853, then returns to 213 after a while.

## Concepts
```
 Stim Packs button click (clicking player's side)
   │  if any selected unit has more than 10 HP
   ▼
 1-byte synced command ──▶ runs in every player's game
   │
   ▼ for each selected unit
 ① Only the tech 0 use requirement is checked ── no unit type check → patch the 28-byte requirement and anyone passes
   │
   ▼
 ③ Stim body             ── HP −10 · Stim Timer 37 · recompute speed → reverts on its own over time

 ② Showing the button    ── a condition that scans all 12 selected slots + insertion in slot order
```

### ① The 28-byte use requirement — stim that never asks for a unit type
→ Concept card: [Requirement table](concepts/unit-reqs.md)

When the Stim Packs button is clicked, the clicking side only checks whether any selected unit has more than 10 HP, then sends a 1-byte synced command. The receiving side walks the selected units one by one, checks only whether each passes the tech 0 (Stim Packs) use requirement, and applies stim right away. There is no unit type check anywhere.
- The stock Marine/Firebat restriction lives only in the 28-byte tech 0 body inside [Tech Use Req Data](reference.md#eud-514a48) (a fixed entry in that global table, `0x514A4C`–`0x514A67`, seven 4-byte cells).
- Leave the terminator `0x514A68` (`0xFFFF`) alone and fill just those 28 bytes in place with `0xFF0FFF0F` (pass if researched) or `0xFF1EFF1E` (always pass). The later techs keep their start positions, so nothing else breaks.
- The research-gated mode is switched per player through the tech 0 cell of [SC Technologies Researched (0-23)](reference.md#game-de54). In either mode the tech 0 cell of [SC Technologies Available (0-23)](reference.md#game-dd34) must be `1`.

```eps
// Fill only the seven tech 0 cells in place; never touch the terminator
if (wread(0x514A68) != 0xFFFF) return 0;
const fill = (mode == MODE_ALWAYS_OPEN) ? 0xFF1EFF1E : 0xFF0FFF0F;
for (var i = 0; i < 7; i++) {
    dwwrite(0x514A4C + i * 4, fill);
}
SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF);   // redraw the command card now
```

### ② Showing the button — a 12-slot condition and slot order
→ Concept card: [Command card](concepts/button-set.md)

For each target card, copy its original buttons, add a Stim Packs button in slot 6 (icon `237`, strings `334`/`346`), build the new array in a separate storage area (from `0x52F600`) and point that card's row in [s_button Offset](reference.md#eud-5187e8) at it. The Probe's basic build menu is left untouched.
- **Condition function**: when drawing the card, the game passes the condition only the highest-ranked lead unit of the selection. The stock Marine Use Stimpack condition checks only that lead, so a hallucinated lead hides the button for the other 11. Using the stock Use Spider Mines button's condition instead scans all 12 selected slots and shows the button if any real unit is there.
- **Action function**: the stock Use Stimpack button's action is used as-is. It checks for more than 10 HP and sends the standard 1-byte synced command.
- **Slot order**: the card builder assumes slot numbers in the button array ascend and scans slots 1–9. The slot-6 stim button must come before anything in slot 7 or above (Yamato and Scarab `7`, Load `8`, Unload and Cancel `9`) or it is skipped; slot 6 is free on every target card, so nothing overlaps.
- Rows connected: mixed-selection cards `244` (normal), `246` (cloak) and `247` (burrow), plus the single cards `162` (Photon Cannon), `12` (Battlecruiser), `42` (Overlord), `65` (Zealot), `68` (Archon) and `83` (Reaver). Afterwards write `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) to redraw the card immediately.

### ③ Stim body — speed floor, double fire rate, ends on its own
→ Concept card: [Status timers and disable checks](concepts/status-timers.md)

The stim body ignores shields and invincibility and subtracts only 10 from [HP](reference.md#cunit-08) (HP must be above 10), sets [Stim Timer](reference.md#cunit-115) to `37` and recomputes speed. [Shield Points](reference.md#cunit-60) are untouched.
- Regular flying movers get their boosted value raised to a floor of `853`, so the Overlord's [Flingy Top Speed](reference.md#cunit-34) jumps from `213` to `853` (4×).
- Units that walk by movement animation (Zealot, Reaver) take 1.5× steps, with any step under 3.33 pixels raised to 3.33 pixels, making Zealots 1.5× as fast and Reavers about 2.3× as fast.
- The Photon Cannon has an empty movement animation, so that part just ends without a crash, and only its attack interval halves (`22` → `11` frames). The Battlecruiser goes from `30` to `15` frames.
- The timer drops by 1 every 8 frames, nominally 37 × 8 = 296 frames. The first decrement lands 0–7 frames later depending on where the unit is in its own 8-frame cycle, so in practice it hits 0 after 288–295 frames and the engine restores the original speed. No per-frame trigger is needed to watch it.

## Caveats
- **The changed tables are shared by the whole map.** The tech 0 use requirement and the nine [s_button Offset](reference.md#eud-5187e8) rows apply to every player and every unit of those types. If the stock rules are needed again, back them up with `saveOriginals()` at map start and restore the seven cells and nine rows at once with `restoreOriginals()`.
- **Write exactly 28 bytes.** Overwriting the terminator `0x514A68` (`0xFFFF`) breaks the boundary of the next tech (Lockdown) and can run past the offset table. Even in always-pass mode (`0xFF1EFF1E`) the per-player tech 0 availability cell must be `1` to pass.
- **Protoss buildings like the Photon Cannon must be complete and powered.** Without Pylon power, neither stim nor attacks work.
- **10 HP is a hard floor.** The Archon, whose max HP is exactly 10, fails the `HP > 10` check and can never use it, and a Photon Cannon worn down to 10 HP stops responding to the button.
- **Some things it does not reach.** Siege Tanks and Goliaths only get faster hull movement; their turret attack speed is unchanged. The Reaver only gets about 2.3× movement speed. Every unit plays the stock Marine stim voice.
