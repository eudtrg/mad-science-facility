# A Three-Tier Cooldown Skill on a Single Hotkey

## What the video shows
Jim Raynor's command card has skills in slots 7, 8 and 9, all on the hotkey G. The on-screen text shows each slot's ready (RDY) or cooldown (CD) state and the slot that fires next.

- `[J]`: pressing G three times fires slot 7 → slot 8 → slot 9 in turn. Each slot sets off a different effect shaped like a Zealot, an Archon or a Battlecruiser, and a used slot turns grey.
- `[K]`: when slot 7's cooldown ends first, the next G goes back to slot 7. With all three on cooldown, pressing G fires nothing.

## Concepts
```
 ① Hotkey scan      ── walks slots 1 to 9, skips disabled slots and runs only the first match
        │ slots 7, 8 and 9 share the hotkey G
        ▼
 ② Grey toggle      ── the tech-use condition reads one "researched" byte and returns +1 (on) / −1 (grey)
        │ pressing an enabled slot
        ▼
 ③ Synced cast      ── the cancel-train command shifts the queue by one → the changed slot tells which skill
```

### ① Hotkey scan — disabled slots are skipped automatically
→ Concept card: [Command card](concepts/button-set.md)
The command card hotkey handler walks the control list from slot 1 to slot 9 and skips controls with the disabled mark. Among enabled slots it runs only the first button whose `stat_txt.tbl` hotkey letter matches, then returns.
- With the description string of the slot 7, 8 and 9 buttons all set to `675` (hotkey G), slots greyed out by cooldown are passed over and only the frontmost enabled slot fires.
- If all three are disabled, it skips to the end and sends no command.
- The button set is an 8-button array (Move, Stop, Attack, Patrol, Hold + three skills) hooked to the hero type's row of [s_button Offset](reference.md#eud-5187e8).

### ② Grey toggle — one research byte turns a slot on or off
→ Concept card: [Requirement table](concepts/unit-reqs.md)
The skill slots use the tech-use condition function of stock spell buttons. It evaluates that tech's condition list in [Tech Use Req Data](reference.md#eud-514a48).
- Write `[tech number, 0xFF0F, 0xFFFF]` into the entries of the borrowed techs 25 (Disruption Web), 27 (Mind Control) and 28 (Dark Archon Meld). `0xFF0F` is a condition that only checks "researched".
- `0xFF0F` reads that player's [BW Technologies Researched (24-43)](reference.md#game-10050) byte and returns `+1` (enabled) for `1`, or `−1` (grey) with error code `0x08` for `0`. On a negative result the command card sets the slot's disabled mark, and since the error code is not `0x15` the tooltip string is not overwritten.
- The three techs are also set to `1` in [BW Technologies Available (24-43)](reference.md#game-ff60). After that, flipping only the research byte between `0` and `1` and writing `0xFFFF` to [Current Button Set](reference.md#eud-68c14c) changes the grey state in the same frame.
- Fill all 44 cells of [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8) with stock values, but point them at the new condition lists: 25 stays at its stock `304`, 27 becomes `307` instead of the stock `319`, and 28 becomes `310` instead of the stock `314`. If even one `0xFFFF` is left, lazy initialization overwrites the offsets.

```eps
// Global BW Technologies Researched table: 20 cells per player; techs 25, 27, 28 are cells 1, 3, 4
function setSlotReady(player, slot, ready) {
    var off = 255;
    if (slot == 7) off = 1; else if (slot == 8) off = 3; else if (slot == 9) off = 4;
    if (off == 255) return 0;
    bwrite(0x58F140 + player * 20 + off, ready != 0);  // 1 enabled, 0 grey
    SetMemoryX(0x68C14C, SetTo, 0xFFFF, 0xFFFF);       // redraw the command card now
    return 1;
}
```

### ③ Synced cast — the queue slot tells which skill fired
→ Concept card: [Build queue](concepts/build-queue.md)
The skill slots use the action of the stock cancel-train button, with arguments `1`, `2` and `3`. The action sends a synced command, and the handler, without checking for a building, removes that numbered slot from the build queue of the single selected finished unit and shifts the rest forward by one.
- Put the building unit numbers `106`, `109`, `111`, `112` and `113` into the hero's five queue slots ([Build Queue 1](reference.md#cunit-98) to [Build Queue 5](reference.md#cunit-a0)), with [Build Queue Slot](reference.md#cunit-a4) at `0`.
- Each frame the trigger compares slots 1–3 with their original values. A change in slot 1 means slot 7's skill fired, slot 2 means slot 8, slot 3 means slot 9. After detecting it, refill all five slots.
- Because the queue holds building numbers, the cancel handler's building check skips the resource refund and minerals and gas stay the same. Slot 4 (`113`) catches an accidental `ESC`, so slot 9 does not fire by mistake.
- The check uses only synced commands and the queue, never a local UI address, so every player gets the same result.

```eps
function pollFallthroughCast(u) {
    if (wread(u + 0x9A) != 109) { armCastQueue(u); return 7; }
    if (wread(u + 0x9C) != 111) { armCastQueue(u); return 8; }
    if (wread(u + 0x9E) != 112) { armCastQueue(u); return 9; }
    if (wread(u + 0xA0) != 113 || wread(u + 0x98) != 106 || bread(u + 0xA4) != 0)
        armCastQueue(u);  // other changes such as a caught ESC: just refill
    return 0;
}
```

## Caveats
- **The tables used are shared by all players.** [Tech Use Req Data](reference.md#eud-514a48), [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8), the button array and the [s_button Offset](reference.md#eud-5187e8) row are global. The button array used in the demo is the stock Ghost's 9-button array, so in maps that also use Ghosts pick another unused array or restore the original values afterwards.
- **The three borrowed techs lose their original use.** The requirements of Disruption Web, Mind Control and Dark Archon Meld change, and that player's BW tech available/researched bytes are tied to the skill cooldowns.
- **This only works in letter-based hotkey modes.** Falling through on a shared description string works with standard and custom (string-based) hotkeys. Grid hotkey mode uses a fixed key per slot position, so it behaves differently.
- **The hero must be selected alone.** The cancel-train handler only processes a single selected finished unit. In maps where several units are selected together, keep the hero selected alone or combine this with a different synced input path.
- **Leave no `0xFFFF` in the 44 requirement offsets.** Otherwise lazy initialization overwrites the offsets the moment the mouse hovers over a button.
