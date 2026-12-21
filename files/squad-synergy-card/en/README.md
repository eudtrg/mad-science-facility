# A Synergy Command Card for Mixed Squads

## What the video shows
A Marine, a Firebat and a Medic stand in a row. The Firebat is the squad's hub.

- `[J]`: The Marine alone shows the normal Marine card; the Marine and the Firebat together switch to the 6-button synergy card. With no Medic, the Restoration button stays hidden.
- `[K]`: The Medic and the Marine alone show the default mixed card. Adding the Firebat switches to the synergy card and lights up the `[R]` Restoration button. Clicking a target makes only the Medic cast Restoration.

## Concepts
```
 link field of the Marine · Medic button set rows ──▶ Firebat (hub)
        │
 ① Hub promotion        ── walk all 12 selection slots; when a link field matches, promote the card to the hub
        │                   even if the default mixed card was written first, meeting the hub overwrites it
        ▼
 ② Selection-aware buttons ── "2 or more units" and "any of 12 slots" conditions read the selection themselves
        │
        ▼
 ③ Tech requirement table ── lay out always-true · Marine · Medic checks and prefill all 44 start offsets
        │
        ▼ on button press
 ④ Synced skill          ── the command goes only to units that meet the condition (the Medic)
```

### ① Hub promotion — turns a mixed selection into a dedicated card
→ Concept card: [Command card](concepts/button-set.md)

A row of [s_button Offset](reference.md#eud-5187e8) is 12 bytes: button count, button array address and a link field (stock `0xFFFF`). The selection check walks the 12 selection slots, comparing the first unit's button set SI with each unit's button set DI.
- When the two array addresses differ: if DI's row links to SI, SI stays; if SI's row links to DI, the card is promoted to DI.
- If neither, it writes the default mixed card `0xF4` (244) but does not stop the loop, and keeps SI.
- So with Firebat `32` written into the link fields of the Marine (0) and Medic (34) rows, selecting in the order `[Medic, Marine, Firebat]` has the first two write `0xF4`, but at the last unit "Medic row links to 32" holds and the card is overwritten with `32`. Selecting a single squad member keeps its own card.
- The hub row is row 32 in the [s_button Offset](reference.md#eud-5187e8) table (fixed entry `0x518968` of that global table). Point it at a 6-button array built in an unused button array slot and leave its link field at `0xFFFF`. Stock Marine and Firebat share one button array, so the hub gets an array of its own.
- Clear the cloak and burrow bits in the hub's [Units.dat - Advanced Flags](reference.md#eud-664080) (`& 0xFFEBFFFF`) so a special card cannot override the hub card in a mixed selection.

```eps
// hub row (inside initSquadSynergyCard)
const row = S_BUTTON + hubUid * 12;
dwwrite(row, 6);                     // 6 buttons
dwwrite(row + 4, ARR_SYN);           // synergy button array
dwwrite(row + 8, 0xFFFF);            // the hub itself links nowhere
const flagPtr = UNIT_FLAGS + hubUid * 4;
dwwrite(flagPtr, dwread(flagPtr) & 0xFFEBFFFF);   // clear cloak/burrow bits

function linkSquadMember(memberUid, hubUid) {
    dwwrite(S_BUTTON + memberUid * 12 + 8, hubUid);   // member → hub
    SetMemoryX(CUR_BTNSET, SetTo, 0xFFFF, 0xFFFF);    // redraw the card
}
```

### ② Selection-aware buttons — the trigger never reads the selection
Two stock button conditions look at the whole selection.
- "Squad of 2 or more": after passing tech 23's requirement, it returns grayed (`-1`) for 1 selected unit and enabled (`+1`) for 2 or more.
- "Any of 12 slots": it evaluates the given tech's requirement on all 12 selection slots and returns enabled (`+1`) as soon as one unit passes, otherwise hidden (`0`) or grayed (`-1`).

The synergy card's six buttons are move, stop, attack, hold (2-or-more condition), Stim Pack (`[T]`, tech 21 condition) and Restoration (`[R]`, tech 22 condition, Use Tech action with tech 24). The trigger reads no selection data at all; the engine lights Stim Pack when a Marine is in and Restoration when a Medic is in.

### ③ Tech requirement table — Marine/Medic checks and start offsets
→ Concept card: [Requirement table](concepts/unit-reqs.md)
- Lay out three entries near the end of [Tech Use Req Data](reference.md#eud-514a48) (`0x22C` bytes from the table start). Tech 23 has no conditions and is always true, tech 21 is "current unit is Marine" (`0xFF02 0`), tech 22 is "current unit is Medic" (`0xFF02 34`), followed by an end `0xFFFF`.
- Fill all 44 entries of [Techdata.dat - Dat Requirement Offset](reference.md#eud-6562f8) with no `0xFFFF` left (tech 21 `281`, 22 `285`, 23 `279`, 24 `143`, the rest at stock positions). When the queried tech's start offset is `0xFFFF`, the tech requirement check rescans the table and overwrites the offsets. Prefilling blocks both the overwrite at initial load and the mismatch in multiplayer when windows hover the button at different times.
- Turn on the per-player tech tables: Stim Pack (0) and check techs 21, 22, 23 in [SC Technologies Available (0-23)](reference.md#game-dd34), Stim Pack in [SC Technologies Researched (0-23)](reference.md#game-de54), and Restoration (tech 24) in [BW Technologies Available (24-43)](reference.md#game-ff60) and [BW Technologies Researched (24-43)](reference.md#game-10050), all set to `1`.

```eps
const b = TECH_REQ + 0x22C;
wwrite(b + 0, 0x0017);  wwrite(b + 2, 0xFFFF);      // tech 23: always true
wwrite(b + 4, 0x0015);  wwrite(b + 6, 0xFF02);      // tech 21: current unit is
wwrite(b + 8, 0);       wwrite(b + 10, 0xFFFF);     //          Marine (0)
wwrite(b + 12, 0x0016); wwrite(b + 14, 0xFF02);     // tech 22: current unit is
wwrite(b + 16, 34);     wwrite(b + 18, 0xFFFF);     //          Medic (34)
wwrite(b + 20, 0xFFFF);                             // end of table
for (var i = 0; i < 44; i++) {
    wwrite(TECH_REQ_OFF + i * 2, TECH_REQ_INIT[i]); // fill all 44 entries
}
```

### ④ Synced skill — the command reaches only units that qualify
The Restoration button finds a Medic with enough energy among the 12 selection slots and opens the targeting cursor. On a target click, the targeted-command split skips the Marine and the Firebat and gives only the Medic [Use Ability (Restoration)](reference.md#dat-orders-180). It is a normal command packet, so every client applies it the same way.

## Caveats
- **Run setup and linking in every window on the same frame.** The s_button rows, button array, tech requirement table, tech start offsets and the hub's Advanced Flags are shared by every unit of that type and every player; the four tech tables are synced per-player values. [Current Button Set](reference.md#eud-68c14c) is this window's UI value, so never mix what you read from it into synced branches. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
- **Without the hub in the selection it falls back to the default mixed card.** Selecting only the Medic and the Marine shows the `0xF4` card.
- **Give the hub its own button array.** Stock Marine and Firebat share one array, and editing it changes the members' solo cards too.
- **Write the requirement tables on the 2nd tick.** The engine overwrites them with initial values on frames 0–1.
- **Restoration casts on any non-building ally, even at full health.** Stim Pack uses `[T]` and Restoration `[R]`, so they do not clash with the demo keys `[J]`, `[K]` and `[L]`.
