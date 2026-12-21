# SCR UMS Reference

<a id="eud-514178"></a>

## Unit Reqs data

`0x514178` · 1090B · RW

A data array that holds unit production and construction requirements as a WORD bytecode sequence. The valid part, excluding alignment bytes, is evaluated by the interpreter dedicated to unit production.

**Behavior**

- Unit production requirements are handled by a dedicated interpreter, separate from the common interpreter family used by order, research, tech use and upgrade requirements.
- In unit requirement processing, the linked unit type and tech state are evaluated by separate predicates, so it does not behave the same as the common interpreter's default path.
- Each unit's start offset (Units.dat - Dat Requirement Offset) is set at initialization to its real position in the built-in sequence. The start value of an unassigned unit can be 0.
- After changing requirements and research state, refreshing the display cache makes the command card button color follow the new conditions too.
- Units.dat - Dat Requirement Offset (0x660A70) is first filled with 0xFFFF, and the whole array is filled in when the first requirement evaluation meets 0xFFFF, so values written before that are overwritten.
- Production checks and prerequisite building lookups read Units.dat - Dat Requirement Offset again every time, so if that value is changed during the game to another entry's position, that condition is used from the next check on.
- A unit already in progress in the build queue does not check requirements or research state again on completion, so it still finishes even if the conditions are changed.

**Caveats**

- A value written to a requirement WORD in the first trigger cycle of the game (frame 1) can be overwritten and lost during initialization, so write it from frame 2 on for it to stay.
- Passing the production requirements and the command card button's enabled display are separate, so a restricted unit's button can still look enabled.
- Completing a Set Deaths action is separate from actually consuming the registered entry, and some entries can be restored from a copy during cleanup.

**Uses**

- Tie a specific tech research state or condition to unit production rules so that only requests that pass the condition enter the build queue.

<a id="eud-660a70"></a>

## Units.dat - Dat Requirement Offset

`0x660A70` · 2B × 228 · RW

The start offset in the requirements table (Unit Reqs data) checked when a unit is produced or built.

**Behavior**

- This value is read directly at every production check, so changing it to another valid requirement position makes that requirement apply from the next check, and the check fails if it is 0.
- It starts as 0xFFFF and the first check fills the whole table, so a value written before that is overwritten.

<a id="game-5cf4"></a>

## Completed Unit Counts Table

`0x584DE4` · 4B × 2736 · RW

The whole completed unit count table, recording the number of units whose construction · training · morph has finished as 228 unit types × 12 player columns (4 bytes × 2,736 entries).

**Behavior**

- Unlike the all-unit count table, which also counts incomplete units, it counts only completed units. The Command condition reads the all-count table or the completed-count table depending on the comparison type.
- It is a persistent count table, separate from the temporary cache for area queries (Bring).
- For units under construction or morphing and for building groups, the all-count table and the completed-count table can differ.

**Caveats**

- There can be a delay between when a unit's death or removal is scheduled and when the table goes down.
- Bring can reuse the earlier cache for the same location, and reading the normal count table or changing a location directly is not the same as the cache invalidation path.
- Building groups have different owned and completed counts, so changing the Command comparison type can change the count for the same condition.
- Depending on construction, training or transport state, it can differ from the all-unit count table or from counts by Command comparison type.

**Uses**

- An observer HUD reads the completed worker count together with the death, resource and supply tables and shows a summary.
- Checks only completed production buildings and unit types, leaving out ones under construction, for maximum count limits or state branches.

<a id="game-b274"></a>

## Death Table Start

`0x58A364` · 4B × 2736 · RW

The start of the death table, which stores death counts (Deaths) per unit type and per player as 4-byte integers, and the base point for extended memory (EPD) address math. The normal range is 228 types × 12 players, and the entry number is unit number × 12 + player number.

**Behavior**

- Each entry is at base address + 4 × player + 48 × unit. With a unit number of 228 or more in the Deaths condition or SetDeaths action, it serves as the base point for reading and writing other supported game memory in 4-byte units (EPD).
- When an action changes the current player (CP) value, Deaths · SetDeaths aimed at CurrentPlayer read and write entries based on that value. Adding k × 2^30 to the player value reaches the same entry, because the top 2 bits drop out of the 32-bit address formula (base + 4 × player).
- Add in SetDeaths wraps around as unsigned 32-bit, and Subtract stops at 0 (saturates). Masked writes (DeathsX · SetDeathsX) compute only on the operands split out by the mask and keep the bits outside the mask.
- A direct slot target or a direct index into the table also writes to the columns of empty slots and of players who left or were defeated, but AllPlayers · Force player groups skip that slot from the next trigger cycle after leaving or defeat post-processing (it is still included within the same trigger cycle as the defeat action).
- A change with SetDeaths shows at once in later conditions within the same trigger cycle, and in normal (non-EUD) trigger maps the death table state survives the built-in save and load (single player · LAN).
- The death table is shared game state that every client must keep identical. Command processing runs before triggers, so the result of a synced command such as an alliance change can be copied into a death entry by a shared trigger and then restored, passing a value without a desync.
- An AllPlayers target also processes the P9–P12 columns after P1–P8, so the sum in an AllPlayers Deaths condition includes P9–P12, while a Force target goes through P1–P8 only.
- The passengers of a transport destroyed in combat are also added to Deaths, while Hallucinations and subunits are not.
- SetDeaths on an AllPlayers · Force player group reaches the same range for SetTo · Add · Subtract alike, skipping empty slots but still including the slots of players who reached victory.

**Caveats**

- In maps that use extended memory (EUD) triggers, the game menu's built-in save and load buttons are disabled, so the death table cannot be saved the built-in way. When saving a normal map over LAN, two windows on one PC that share the same save folder hit a file write conflict and rejoining fails.
- An accumulated Deaths condition is not a one-shot event, so it fires again every trigger cycle unless the value is subtracted or reset or a consumed state is kept. Checking for a positive value and clearing it all to 0 merges several deaths in the same frame into one.
- Units removed by the KillUnit · KillUnitAt · RemoveUnit · RemoveUnitAt triggers do not add to the death counter by default, unlike combat deaths. A Preserve trigger that increments a death counter counts trigger cycles, not logic frames, so the real increase per second depends on whether turbo is on.
- If CP is changed temporarily to reach the death table or extended memory and not restored, the following standard triggers aimed at CurrentPlayer target a different player.
- In masked conditions and actions, a mismatch in bit width or alignment between the mask and the compared value can miss the target bits or keep the condition from becoming true again. The SetDeaths action reports completion even when a write to an unsupported or unregistered area is ignored.
- If a death entry that map logic reads and branches on differs between clients, multiplayer state mismatches pile up, so values for local effects only are kept apart from shared state entries.
- Computer units stopping their attacks has nothing to do with this table; it happens because the 1000 computer guard AI slots, which are not returned when a unit dies, fill up and new units get no AI attached.
- In maps without EUD triggers, SetDeaths ignores writes to the P9–P12 columns but the Deaths condition reads those columns. In maps with EUD triggers, both work.
- The self-destruction of Spider Mine · Infested Terran · Scourge, Larva disappearing when the creep recedes, and writing 0 to HP directly do not raise Deaths.
- A trigger owned by AllPlayers · Force runs once per active player every trigger cycle, so empty slots or slots of players who left or were defeated reduce the number of runs and the death count that trigger adds by the same amount.

**Uses**

- Uses the death entries of unused unit numbers as per-player state variables, timers, vote or progress stages, draw counters, sound effect request mailboxes and so on.
- Packs several flags or small-range numbers into one death entry with bit masks or mixed radix to cut the number of states and triggers.
- Used in the packed EPD technique, which uses the dropped top 2 bits to carry a byte offset (0–3) in the high bits, or in dynamic array walks that combine CP context switches with self-modifying SetMemory target address increments.
- Used for encoding external save codes, holding shared received values from chat or key input, and loot, upgrade and reward triggers that consume accumulated kills.

<a id="eud-6d5a6c"></a>

## Cheat Flags

`0x6D5A6C` · 4B · RW

A flag storing the single-player cheat state as a bitmask. Bits 0 and 14 relate to revealing vision of the whole map.

**Behavior**

- Bit 0 (0x0001) reveals both the current vision and the explored state of every map tile, and bit 14 (0x4000) reveals only the current vision, keeping the explored state.
- While the two vision reveal bits are set, the per-round vision reset is skipped, so the revealed whole-map current vision stays.
- In multiplayer the vision reveal bits (0x4001) are cleared and have no effect.
- The screen zoom limit check uses an allow flag to decide whether a zoom as low as 0.25× is allowed.
- In multiplayer mode, the vision update that runs every 100 frames clears bits 0 and 14, so a written value returns to 0 at the next vision update. In single player it does not clear them.

**Caveats**

- Writing 1 to this address changes the real cheat flag to 1 right away, but the write alone does not run the whole-map tile reveal pass, and the value returns to 0 in a later frame.
- In multiplayer the vision reveal bits have no effect.

<a id="eud-68c14c"></a>

## Current Button Set

`0x68C14C` · 2B · RW

The ID (16-bit) of the active button set shown on the local command card, which depends on the currently selected unit or the order menu page.

**Behavior**

- The per-unit button set ID (CUnit+0x94) is 16-bit, and the write path on unit creation or transformation is separate from the UI read path.
- The pointer of the chosen button record is copied to a display object and used from there, so the built-in button set array and the copy on screen are separate.
- Changing an object's button set number changes the command card from the next frame on, while the name, rank, portrait and wireframe stay. A number changed before selection also takes effect when the object is selected later.
- After changing requirements and research state, refreshing the display cache makes the command card button color follow the new conditions too. When a tech use condition changes, the actual cast and the button enabling change with it.
- It changes when the selection changes and when the command card is rebuilt (page switches and so on) if the new button set number differs from the current value, and it is never synced with other clients.
- Tech that picks a target returns to the default card after execution · cancel, while buttons that send a command right away without a target keep the current page.

**Caveats**

- It is per-client UI display state that changes with the selected card and menu page, separate from the shared production availability table, and shared state is not changed from per-window input.
- On the local console the portrait can change at once, but the name, rank and buttons take effect only after a new selection or a UI refresh.
- A command card button can look enabled even when blocked by a production restriction (button display and the execution check are separate), and after a tech is used the command card can return from a subpage to the default card on its own.

**Uses**

- Reuse an existing command card as an intermediate option screen or next page, and set up the back button on its own.
- Instead of checking the local button set again in every branch, decide it once when the selection changes to cut branching cost.

<a id="eud-5187e8"></a>

## s_button Offset

`0x5187E8` · 12B × 250 · RW*

> +0x00 (count) and +0x08 (linked unit) take effect directly · for the +0x04 pointer, each button's +0x04/+0x08 functions are validated on commit as 0 or one of the 127 allowed (a nonzero mismatch empties that set, and a read failure restores the whole initial 250×12B)

<a id="buttons-sets-summary"></a>

## Button Set Records (98 sets)

`0x515BE8` · 20B × 554 · RW*

> Only the 127 allowed button functions can be assigned (+0x04/+0x08 · an unregistered value empties the button set)

An array of 20-byte command card button records referenced by the built-in button sets (250 rows, 12-byte header per row). One record groups the position, icon, condition, action and tooltip fields.

**Behavior**

- The 250 built-in button set headers reference 554 unique button records at a 20-byte stride, 896 times in total.
- Command card display slot numbers start at 1, but button record array indexes count from 0, skipping empty slots.
- The button validity callback checks the low byte of the button argument and context such as the local player. If it returns 0, the next candidate record is tried.
- The pointer of the chosen button record is copied to a display object and the UI uses that displayed copy, so the original record array and the copy currently on screen are different things.
- [Position +0x00] A 2-byte field inside the 20-byte button record that sets the display slot position on the command card (3×3 grid).
- Command card display slots use 1-based numbers starting at 1, but button record array indexes count from 0, skipping empty slots.
- When the button validity callback checks the low byte of the button argument and context such as the local player and returns 0, the next candidate record is tried, so several candidates can sit in the same slot.
- The first field of the 20-byte button record referenced by the built-in button sets (250 rows × 12B).
- [Icon +0x02] A 2-byte field inside the 20-byte button record that sets the icon frame number drawn on the command card.
- It sits right after the position field in the 20-byte button record array referenced by the built-in button sets (250 rows × 12B).
- Display slots are 1-based, but button record indexes count from 0, skipping empty slots.
- Changing the icon frame changes only what the command card shows. It is separate from the real production, order and energy logic.
- [Tooltip +0x10] A 2-byte field inside the 20-byte button record that sets the tooltip text (a stat_txt.tbl string index) of a command card button.
- It is part of each entry of the 20-byte button record array referenced by the built-in button sets (250 rows × 12B).
- The command card's tooltip text, DAT costs (Units.dat and others) and internal action functions are managed through separate paths.
- stat_txt.tbl text and map strings (STR/STRx) differ in display path, reserved length and encoding.
- [Tooltip Aux +0x12] A 2-byte auxiliary argument field inside the 20-byte button record that is passed to the condition check callback and the tooltip display.
- The button validity callback uses the low byte of this button argument and context such as the local player. If it returns 0, the next candidate record is tried.
- Some display candidate branches change a 2-byte (WORD) field in the record, but it is not a fixed state value of every normal button.
- Tech buttons that pick a target return to the default card after execution · cancel, while buttons that send a command right away without a target, such as upgrades, keep the current page.
- Tooltip text is read from the built-in string resource by the button record's string number when the command card refreshes or on mouse hover, and overwriting stat_txt.tbl Pointer Alias (0x6D5A30) does not carry over to it.

**Caveats**

- Even if swapping button records shows a button and cost on the command card, the unit may not be able to actually carry out that order, tech or morph.
- What button set and requirement edits can control is separate from engine-internal execution logic such as loading, shields and special orders.
- Reusing an existing command card as a submenu page can make it return to the default card on its own after a tech is cast.
- The serialized record bytes alone do not tell what each internal field means. Editing display fields is different from changing internal action function pointers.
- Even if placing a button position shows an icon and cost on the card, the unit may not be able to actually carry out that order or morph.
- The local command card's row layout and icons can differ per client and are separate from shared order behavior.
- The local command card's icons and row layout can differ per client and are separate from shared order execution rules.
- stat_txt.tbl text and map strings are stored and used along different paths, so each has its own reserved length and encoding.
- The local command card's icons, tooltips and row layout can differ per client. Changing only the tooltip does not change shared order behavior or the real resource or energy spending.
- The meaning of this auxiliary argument (unit, tech, upgrade or order number and so on) depends on the callback linked to each button.

**Uses**

- Swap the position, icon and tooltip display fields of standard button records to build map-specific command panels, skill selection panels and intermediate option pages.
- Place dedicated production buttons and read the build queue record or order bytes as map input instead of real production (tell apart the differences on cancel and multi-selection).
- Disable the normal buttons of display-only objects (for example, mounts), or store per player only a few command card object references to cut down full scans.
- Place back buttons and tech buttons in the wanted command card slots on map-specific command panels or intermediate option screens.
- Swap the icons and tooltips of standard button slots to match tech choices and stat combinations, building map-specific command panels and skill cards.
- Show selection candidates with the icons of existing production buttons, and do the real handling by reading the build queue record and turning it into the wanted building or effect.
- Swap the icons and tooltips of standard button slots to match tech choices or stat combinations, showing a map-specific command panel and tech descriptions (mana, cooldown and so on).
- On a selection change, assemble the buff and armor display text only once, or write only active buffs to the status panel string.
