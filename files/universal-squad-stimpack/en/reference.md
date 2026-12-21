# SCR UMS Reference

<a id="eud-514a48"></a>

## Tech Use Req Data

`0x514A48` · 688B · RW

A data array that holds the requirements to use (cast) active techs as a WORD bytecode sequence.

**Behavior**

- Unlike unit production requirements, which use a dedicated interpreter, it calls the common requirement interpreter family, as do orders, research and upgrades.
- The valid part, excluding alignment bytes, is consumed to evaluate tech use conditions.
- When a tech use condition is changed to something like owning a specific building, both the tech's button enabling and whether it can actually be cast follow the new condition.

**Caveats**

- Even if editing tech use conditions makes a button show up, it does not change execution of orders the unit cannot originally cast or internal behavior such as loading or shields.
- It uses the common interpreter, so its bytecode behavior can differ from the dedicated predicates of unit production requirements.

**Uses**

- Set a tech use requirement such as owning a specific building to control both the command card button enabling and the actual tech cast.

<a id="game-de54"></a>

## SC Technologies Researched (0-23)

`0x58CF44` · 288B · RW

A table that stores, one byte each, whether each of the 12 players has finished researching each original tech (ID 0–23, 24 techs).

**Behavior**

- At map load the availability table and the completion table are each initialized from the classic tech chunk (PTEC, 12×24 entries) or the expansion chunk (PTEx, 12×44 entries): a nonzero flag applies the shared value and 0 applies the per-player value.
- In unit requirements processing, the linked unit type and tech state are evaluated by dedicated predicates that differ from the common interpreter.

**Caveats**

- When working with all 44 techs, also read and write the BW Technologies Researched table, which holds expansion techs 24–43.
- The layout of the original chunks in the map file (PTEC 912B, PTEx 1,672B) is separate from the runtime table.

**Uses**

- Read it together with the expansion tech array (24–43) to save and restore a per-player snapshot of tech state.
- Detect players who have just finished a research, consume the flag and send one notice per target.

<a id="game-dd34"></a>

## SC Technologies Available (0-23)

`0x58CE24` · 288B · RW

A table that stores, one byte each, whether each of the 12 players can research (has available) each original tech (ID 0–23, 24 techs).

**Behavior**

- At map load it is initialized from the classic tech chunk (PTEC, 12×24 entries) or the expansion chunk (PTEx, 12×44 entries): a nonzero flag applies the shared value and 0 applies the per-player value.
- For the same player and tech index, research availability (this table) and research completion (SC Technologies Researched) are kept in separate tables.

**Caveats**

- Availability of the Brood War expansion techs (ID 24–43) is stored in a separate table, so handle both tables when working with all 44 techs.
- The layout of the original chunks in the map file (PTEC 912B, PTEx 1,672B) is separate from the runtime table.

<a id="eud-5187e8"></a>

## s_button Offset

`0x5187E8` · 12B × 250 · RW*

> +0x00 (count) and +0x08 (linked unit) take effect directly · for the +0x04 pointer, each button's +0x04/+0x08 functions are validated on commit as 0 or one of the 127 allowed (a nonzero mismatch empties that set, and a read failure restores the whole initial 250×12B)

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

<a id="cunit-08"></a>

## HP

`0x59CCB0` · 4B × 1700 · RW

A 32-bit integer field holding the unit's current hit points in 1/256 fixed point (displayed HP × 256).

**Behavior**

- A displayed HP of 1 equals a raw value of 256. The console UI rounds up when the low 8 bits are not 0 (1 more than division by 256, which rounds down).
- After a normal non-negative damage subtraction, HP either stays positive or is stored as 0 on the other branch. While Defensive Matrix protection remains, the protection absorbs damage first and HP loses only a fixed minimum damage.
- Changing max HP in Units.dat during the game changes the max shown in the selection panel for units that already exist, but their current HP stays the same.
- When a unit is created with unit properties, the HP argument is at least 1. Modify Unit Hit Points set to 0% leaves a raw value of 1, not 0.
- Building damage overlay states and some orders (max HP thresholds of 2/5, 3/5, 4/5, etc.) switch based on the ratio of current HP to max HP.
- When the owning player is defeated and the unit passes to P12 (neutral), its current HP and movement state stay the same. A slot that failed placement (Sprite=0) can also hold a temporary type and HP within the same tick.
- A unit killed by combat damage ends at exactly 0 HP and never goes negative, while a unit that dies by self-destruction or by a trigger Kill · Remove goes through death processing with HP above 0.
- A unit dying by self-destruction has bit 31 (the top bit) of CUnit+0xDC set, while a unit dying by a trigger Kill · Remove does not.
- When the unit type changes, current HP is converted by the ratio between the old max HP and the new max HP.
- For a unit killed by a bullet hit, HP 0 · the Kills count · Deaths are already reflected in that frame's triggers, and the unit count drops in the next frame.
- Weapon damage · upgrades and the target unit's size are read again on hit, not on firing, and applied to HP.
- Ground splash damage is split into full in the inner radius · 1/2 in the middle radius · 1/4 in the outer radius with fractions dropped, and the final damage is raised to at least 0.5 (raw value 128).
- When the slot of a failed placement is reclaimed in the next frame, only the link pointers · CUnit+0x0C · the order field are read, so writing ordinary fields such as HP in the same frame does not interfere with reclaiming.

**Caveats**

- Compare, add and subtract using the raw ×256 fixed-point value, not display units. To match the console display, account for the round-up of the low 8 bits.
- A unit that entered the death process through KillUnit or the like may keep its HP for some frames instead of dropping to 0 at once. Check survival with Main Order ID (CUnit+0x4D), Sprite (CUnit+0x0C) and Uniqueness Identifier (CUnit+0xA5) together, not HP alone.
- When a map trigger subtracts HP directly, the Invincible state, absorption by Shield Points (CUnit+0x60) and underflow to 0 or below are handled separately.
- If a slot that died at 0 HP keeps a leftover Build Queue Slot (CUnit+0xA4) value, input-detection units can stop responding, so a cleanup pattern resets it to 0.
- Very large HP beyond the 32-bit fixed-point display range is not stored in this field directly. It is kept in a separate user array, and only actual damage is subtracted and restored.
- When a value above max HP is written, Zerg units with HP regeneration are cut down to max HP in the next frame, while units without regeneration keep the excess HP until healed · repaired.
- Writing 0 to HP through EUD does not kill the unit, and damage processing also skips units with 0 HP, so the unit stays. Deaths does not go up in this case either.
- When a unit is hit several times in one frame, the last attacking player (CUnit+0x90) is overwritten on each hit, so triggers at the end of the frame cannot identify the earlier attackers.

**Uses**

- The difference between the previous frame's HP and the current HP is used for damage number dot displays, virtual HP subtraction for very large bosses, and restoring the base HP after accumulating building damage (target dummy measurement).
- Builds per-type HP regeneration, healing tied to kill count, Stim Packs HP cost, and custom damage exchange rules based on comparing HP with the attack target.
- Normalizes current HP and shields to draw a custom HP bar or tick marks under the unit with dots, or prints them as HUD text.

<a id="cunit-115"></a>

## Stim Timer

`0x59CDBD` · 1B × 1700 · RW

A timer holding the remaining duration of the Stim Packs (Stimpack) effect. While nonzero, the movement and attack speed boost applies, and it goes down by 1 on a multi-frame period.

**Behavior**

- Unlike Remove Timer (+0x110), which goes down every frame, it is a periodic status effect timer reduced by 1 every several frames.
- When the iscript move opcode runs and Stim Timer is not 0, it is added together with SpeedUpgrade (0x10000000) into the speed boost, raising movement speed to 1.5 times the base. Even with both conditions on, the boost multiplier caps at 1.5×.
- If Ensnare Timer (+0x116) is also nonzero, the boost (+1) and slow (-1) corrections cancel out.

**Caveats**

- Its countdown period differs from Remove Timer (+0x110), so setting the same real duration takes a different raw value conversion.
- Matrix Timer (+0x114), Ensnare Timer (+0x116) and Lockdown Timer (+0x117) sit next to it in the same DWORD, so DWORD writes use mask operations.

**Uses**

- Combines an HP cost, the Stim Packs timer and local voice on infantry units to make a custom Stim Packs skill or per-type auto-Stim rules.
- Writes a nonzero value to iscript move-based units and projectiles (Scarabs, etc.) to speed up movement 1.5 times without upgrades.

<a id="cunit-60"></a>

## Shield Points

`0x59CD08` · 4B × 1700 · RW

Holds the unit's current shields as a raw fixed-point value (displayed shields × 256). Used for damage settlement, the status panel display and shield regeneration checks.

**Behavior**

- Like HP, it is stored as a raw value equal to the displayed value times 256. A raw value of 1–255 shows as less than 1 shield, but it is still distinct from a raw 0.
- In damage calculation, the shield path first subtracts from the raw shield value and stores it, then runs the follow-up checks and subtracts the rest from HP.
- The default status panel update compares the current HP, shields and energy and reflects them in the display data.
- The Shield Battery's automatic recharge search (range 128px) does not stop at the first candidate; it requests an approach for every candidate that passes the same-owner and low-shields conditions.
- Whether a unit has shields and its maximum are defined in Units.dat Has Shields and Shield Amount, and the actual current value is updated in this instance field.
- Combat damage is taken from shields only when the raw shield value is 256 or more, and the deduction is capped at the current value, so shields never go negative and raw values 1–255 do not block damage.
- Within one frame, natural shield regeneration (raw value +7), combat damage deduction and trigger execution run in that order, so triggers read and write the value after regeneration and damage are done.

**Caveats**

- Comparisons and arithmetic are done in × 256 units. Using the displayed value as is applies only 1/256 of the wanted amount.
- When implementing custom direct damage, the invincible state (Invincible), Defensive Matrix absorption, shields absorbing first and the HP floor are handled separately.
- Within the same frame, depending on the order of the engine's natural shield regeneration, damage settlement and trigger writes, leftover shields can still be consumed even if shields are overwritten with 0.
- This is synchronized multiplayer state, so changing it differently by local conditions causes a desync.
- For a unit with units.dat Has Shields off, a value written to this field is not used for the status display · damage absorption · natural regeneration.
- The game crashes when a unit whose image has no shield-hit overlay, such as a trap with Has Shields turned on, takes damage while it still has shields.

**Uses**

- Custom shield regeneration and damage systems: adds to or subtracts from the raw shield value directly by Unit Type and player upgrade level to implement upgraded shield regeneration or fixed damage rules.
- Custom HP and shield bars and number displays: normalizes the raw HP and Shield Points values to show tick bars or dot graphic numbers under the unit.
- Combat damage measurement: sums the net decrease of HP and Shield Points before and after firing to compute each shooter's actual hits and damage.

<a id="cunit-34"></a>

## Flingy Top Speed

`0x59CCDC` · 4B × 1700 · RW

A 32-bit field holding an individual unit's Flingy top movement speed, initialized at creation from Flingy.dat - Top Speed and the like.

**Behavior**

- Used as the maximum speed a unit can accelerate to in Flingy-controlled movement.
- The iscript setflspeed opcode updates only this field, while the move opcode goes through state correction and updates the current movement speed and the X/Y speed components.
- For iscript-movement units, the initial top speed is the average of the move amounts in the walking animation, and the move run every tick does not update this field.
- Units that call setflspeed repeatedly in their iscript (for example, the Scarab) overwrite this field again at each movement step.
- Weapon cooldown does not read this field. Stim Pack and the attack speed upgrade (CUnit+0xDC bit 29) add +1 and Ensnare adds -1, and if the sum is positive the cooldown is halved (minimum 5).

**Caveats**

- For normal walking units driven by iscript, changing this field does not change the movement coordinates of the same frame, and units that run setflspeed repeatedly get this field overwritten again after firing.
- For the same flight speed all the time, setting it at creation or in Flingy.dat - Top Speed is more efficient than writing it to every unit every tick.
- A unit that walks with iscript move (CUnit+0x27=2) does not read this field in movement processing, so changing it has no effect on its coordinates in later frames.
- At a current speed of 46341 (about 181 pixels/frame) or more, the braking distance calculation overflows and forced deceleration occurs.

**Uses**

- Used to adjust per-unit speed limits of air and flying units with Flingy-controlled movement.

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

<a id="cunit-117"></a>

## Lockdown Timer

`0x59CDBF` · 1B × 1700 · RW

A timer holding the remaining duration of the Lockdown status effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and the number of frames until the first decrement depends on the starting phase.
- If the unit's sprite is re-created, its type changes or it unburrows while the timer is not 0, the engine attaches the Lockdown decoration again through the status decoration reapply path.
- Units with a nonzero timer are excluded from normal multiple selection by the multi-drag selection filter.
- When status overlays are reattached, the new image reads the images.dat drawing function and remapping again at that time, so images.dat values changed beforehand apply to the reattached overlay.
- Casting it again on a unit already under Lockdown attaches no new overlay, and only the timer changes to the larger of the old and new values.

**Caveats**

- Writing only this timer byte with a nonzero value does not stop a unit that is already moving.
- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the Lockdown sphere decoration graphic can stay forever (to clean up the decoration too, set it to 1 and let it expire naturally).
- Matrix Timer (+0x114), Stim Timer (+0x115) and Ensnare Timer (+0x116) sit next to it in the same DWORD, so DWORD writes use mask operations.
- Writing only the timer skips main order processing, so an attack order cannot request a new attack animation, but movement already set continues and the subunit is not turned off either.
- Unburrowing a unit under Lockdown through EUD attaches duplicate overlays (in normal play, unburrowing does not proceed during Lockdown).

**Uses**

- Puts a per-type cap on the Lockdown timer to shorten the stun duration of heroes, bosses and the like.
- Reads a specific unit's Lockdown timer to count hit events or schedule follow-up effects.
- Corrects the return of computer units after a status effect ends so they head to the next location on the path they were following.

<a id="cunit-119"></a>

## Stasis Timer

`0x59CDC1` · 1B × 1700 · RW

<a id="cunit-124"></a>

## Maelstrom Timer

`0x59CDCC` · 1B × 1700 · RW

<a id="cunit-116"></a>

## Ensnare Timer

`0x59CDBE` · 1B × 1700 · RW

A timer holding the remaining duration of the Ensnare slow effect. While nonzero, the movement and attack speed slow applies, and it goes down by 1 on a multi-frame period.

**Behavior**

- When the iscript move opcode runs and Ensnare Timer is not 0, it acts as -1 in the speed correction (when there is no boost), cutting movement speed to 0.5 times the base.
- If Stim Timer (+0x115) or SpeedUpgrade (0x10000000) is on at the same time, the boost and slow corrections cancel out.
- For units whose parent unit and turret are separate CUnits, the parent unit's Ensnare state is not copied to the turret automatically, so it is synced separately.

**Caveats**

- Writing the timer directly does not attach the Ensnare visual decoration automatically; conversely, overwriting the timer with 0 directly can skip the natural expiry cleanup of the existing decoration.
- Matrix Timer (+0x114), Stim Timer (+0x115) and Lockdown Timer (+0x117) sit next to it in the same DWORD, so DWORD writes use mask operations.

**Uses**

- Writes a nonzero value to enemy units or iscript move-based projectiles such as Scarabs to make a slow effect that halves movement speed (0.5×).
- Separates the status effect timer from the on-screen effect order, and on turret-type units syncs the parent unit's Ensnare and Acid Spore states with the turret.

<a id="cunit-118"></a>

## Irradiate Timer

`0x59CDC0` · 1B × 1700 · RW

A timer holding the remaining time of the Irradiate damage-over-time effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and damage is applied once more on the final round when it expires naturally (1→0).
- If sprite re-creation, a type change or unburrowing happens while the timer is not 0, the status decoration reapply path checks the target and attaches the Irradiate decoration again.
- When status overlays are reattached, the new image reads the images.dat drawing function and remapping again at that time, so images.dat values changed beforehand apply to the reattached overlay.

**Caveats**

- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the Irradiate glow decoration can stay forever (to clean up the decoration too, set it to 1 and let it expire naturally).
- Stasis Timer (+0x119), Plague Timer (+0x11A) and Storm Timer (+0x11B) sit next to it in the same DWORD, so DWORD writes use mask operations.

**Uses**

- In a unit traversal, reads the Irradiate timer, owner, coordinates and HP to accumulate custom damage over time or splash damage, then updates HP once.

<a id="cunit-11a"></a>

## Plague Timer

`0x59CDC2` · 1B × 1700 · RW

A timer holding the remaining time of the Plague damage-over-time effect. It goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- It goes down by 1 every 8 frames in step with the Cycle Counter (+0x122) phase, and the number of frames until the first decrement depends on the starting phase.
- On the final round when it expires naturally (1→0), damage over time is applied once more, then the effect and decoration are cleaned up.
- The Stasis Field · Stim Pack · Ensnare · Defensive Matrix · Irradiate · Lockdown · Maelstrom · Psionic Storm · Acid Spore timers also go down and expire together in the same 8-frame cycle as Plague.

**Caveats**

- Writing 0 to the timer directly skips the natural expiry cleanup routine, and the decoration graphic can remain (to clean up the decoration too, set it to 1 and let it expire naturally).
- Irradiate Timer (+0x118), Stasis Timer (+0x119) and Storm Timer (+0x11B) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- Accumulates damage-over-time ticks from the damage state and target area to update HP in one go, or separates the status effect timer from the on-screen effect order to build custom damage-over-time skills.

<a id="cunit-114"></a>

## Matrix Timer

`0x59CDBC` · 1B × 1700 · RW

A timer holding the remaining duration of Defensive Matrix. The initial value on a normal cast is 168, and it goes down by 1 every 8 frames based on Cycle Counter (+0x122).

**Behavior**

- The duration (+0x114), protection amount (+0x112) and front and back decoration images can persist independently of each other, and the protection amount and decorations are cleaned up together only when the timer expires naturally from 1 to 0.
- On casting, the timer and protection amount are always written to the parent unit. The front decoration attaches to the subunit's (+0x70) sprite if there is one, otherwise to the parent unit's sprite, and the back decoration attaches to the parent unit.
- If unit morphing, a siege switch, sprite re-creation or unburrowing happens while the timer is not 0, the matrix decoration is attached again through the status decoration reapply path.
- When overlays are reattached through a morph · siege switch and the like, this timer is cleared to 0 if the changed unit cannot be a Defensive Matrix target.
- The Stasis Field · Stim Pack · Ensnare · Irradiate · Lockdown · Maelstrom · Plague · Psionic Storm · Acid Spore timers also go down by 1 in the same 8-frame cycle, and Blindness (+0x123) and Parasite (+0x121) do not go down.
- The expiry cleanup finds overlays by image number range (front 371–373, back 374–376), not by pointer, and removes only the first match of each.

**Caveats**

- Writing 0 to this timer directly does not run the natural expiry cleanup routine, so the protection amount (+0x112) and matrix decoration graphic remain. To end the effect normally, set the timer to 1 to let it expire naturally, or reset the protection amount to 0 as well.
- Writing only the matrix timer and protection amount as nonzero does not create the decoration automatically; conversely, a state with only the decoration left disappears when the sprite is replaced by unit transformation.
- The warp-in order (174) only changes the graphics and does not reattach status overlays, so status overlays that were there before, such as Defensive Matrix, disappear.
- Unburrowing while under Defensive Matrix attaches duplicate overlays, and since only one of each is removed on expiry, the remaining overlays can stay.

**Uses**

- Sets the timer to 0 and fills only the protection amount (+0x112) to make an invisible shield that absorbs damage without the decoration graphic, or overwrites only the timer with 0 to keep only the decoration graphic.

<a id="cunit-112"></a>

## Matrix Damage Absorption

`0x59CDBA` · 2B × 1700 · RW

Holds the remaining damage absorption of Defensive Matrix in units of 256 times the displayed value. The initial value on a normal cast is 64000 (250×256).

**Behavior**

- The protection amount (+0x112), duration (+0x114) and decoration graphic work independently. Writing a positive value to this field absorbs attack damage without the decoration graphic even if the timer is 0.
- While absorption is active, a hit subtracts only the minimum piercing damage (raw 128, 0.5 HP) from HP, and the rest of the damage is subtracted from this field.
- Even for units with a subunit, the protection amount and timer are always stored on the parent unit.
- The front overlay (images 371–373, by size) attaches to the subunit sprite if there is a subunit and to the parent unit otherwise, and the back overlay (374–376) always attaches to the parent unit's sprite.
- If there is no cast target, the target is not eligible or energy is short, the order ends at once and no protection amount or timer is created, and if the target is out of range the order stays active while approaching.

**Caveats**

- It is in 256× fixed point, so multiply the real damage value by 256 when reading and writing (max 65535, about 256 damage).
- Overwriting this value with 0 does not make the matrix decoration graphic disappear at once; it is cleaned up when the timer (+0x114) expires naturally.

**Uses**

- Writes a value only to +0x112 without casting the matrix to make a temporary damage-absorbing barrier with no visual decoration (an invisible shield).
- Adjusts the protection amount of a cast matrix to control custom barrier values.

<a id="cunit-122"></a>

## Cycle Counter

`0x59CDCA` · 1B × 1700 · RW

A counter that tracks the phase of each unit's periodic state update (8-frame rounds). The decrement timing of status effect timers is set by this counter's rounds.

**Behavior**

- Taking 8 frames (8 trigger cycles) as one round, status effect timers (Matrix, Lockdown, Irradiate, Plague, etc.) go down by 1.
- The number of frames until the first timer decrement depends on the Cycle Counter's starting phase when the status effect is applied.
- On a unit that is completed or not hidden, it goes up by 1 every frame and returns to 0 when it reaches 8, and at that point all status timers, including Stim Pack · Ensnare · Psionic Storm · Maelstrom · Acid Spore, go down together.
- Blindness (+0x123) and Parasite (+0x121) are not timers, so they do not go down at this point.

**Caveats**

- The engine uses this counter directly for status effect timer periods, so overwriting this field to store user state or frame-spreading keys shifts those periods.
- Irradiate Player ID (+0x120), Parasite Flags (+0x121) and Blind State (+0x123) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- Refer to the current phase to predict the exact first decrement and expiry frames of status effect timers.

<a id="cunit-123"></a>

## Blind State

`0x59CDCB` · 1B × 1700 · RW

A 1-byte player bitmask storing the Blind state caused by the Medic's Optical Flare. When it is not 0 the unit's sight range becomes 2.

**Behavior**

- The sight range calculation checks for an unfinished building before Blind; otherwise, when blind (+0x123≠0), it returns range 2 regardless of the sight upgrade or the Units.dat sight value.
- A unit's vision repaint runs on periodic fog update rounds or when it crosses a 32px tile boundary, and each time the blind state and sight radius are read again.

**Caveats**

- Even if the vision conditions of a unit standing still change, the existing lit area does not shrink at once until the next fog update round or tile boundary crossing.
- Irradiate Player ID (+0x120), Parasite Flags (+0x121) and Cycle Counter (+0x122) sit next to it in the same DWORD, so DWORD writes need mask operations.

<a id="cunit-121"></a>

## Parasite Flags

`0x59CDC9` · 1B × 1700 · RW

A bitmask recording, as one bit per player, which players have put a Queen's Parasite on the unit. It can represent the Parasite state of several players at once.

**Behavior**

- It uses an independent bit per player, so Parasite marks from several players can coexist on one unit.

**Caveats**

- Irradiate Player ID (+0x120), Cycle Counter (+0x122) and Blind State (+0x123) sit next to it in the same DWORD, so DWORD writes need mask operations.

**Uses**

- Sets and clears per-player bits so several players share the target unit's vision and state at once, or controls display per player.

<a id="cunit-dc"></a>

## Status Flags

`0x59CD84` · 4B × 1700 · RW

Stores 32 unit states as a bitmask: air, building, cloaked, burrowed, loaded, collision, invincible, upgrade bonuses and more.

**Behavior**

- 32 state bits share one field, so when changing a particular state, preserve the other bits with mask operations.
- Set, clear and toggle in the SetInvincibility trigger action update the Invincible (0x04000000) bit within the same trigger cycle.
- The IsBuilding (0x00020000) and InAir (0x00000004) bits affect registration in the 48px air repulsion grid and the movement state classification (air path at elevation 12 or higher, no-repulsion path below).
- SpeedUpgrade (0x10000000), Stim Timer (+0x115) and Ensnare Timer (+0x116) are all added into the speed correction of the iscript move opcode.
- In nearby cloaking and burrow handling, the RequiresDetection (0x00000100), Cloaked (0x00000200), CloakingForFree (0x00000800) and Burrowed (0x00000010) bits are used in cloak transitions, energy drain and exclusion from drag selection.
- Some unfinished buildings and special state bit combinations affect the sight radius calculation and whether multiple selection is allowed.
- Triggers run after that frame's unit · bullet updates, so invincibility turned on with SetInvincibility blocks combat damage starting from the next frame.
- Weapon cooldown is halved when Stim Timer (+0x115) plus the CooldownUpgrade bit (bit 29) minus Ensnare Timer (+0x116) is positive, and has nothing to do with top speed (+0x34).
- Burrow sets Burrowed (0x10) and CloakingForFree (0x800) together on the animation signal, and unburrow clears both together on the animation signal.
- Cloaking · decloaking of a burrowed unit sets or clears Cloaked · RequiresDetection (0x300) at once, with no gradual transition stage.
- After a cloak order, the image takes 32 frames to become fully cloaked, and decloaking takes 36 frames.
- A unit created with images.dat drawing function 2 · 5 turns on Cloaked · RequiresDetection (0x300) by itself at frame 29 and enters the real cloaked state.
- Normal movement changes the integer position (CUnit+0x28) · the ×256 position (CUnit+0x2C · +0x30) · the sprite position together in the same frame, and target · precise coordinates written by a trigger take effect in the next frame's movement processing.
- When an order with orders.dat Interruptible 0 is active, bit 0x1000 is set, and while 0x1000 or 0x2000 is set, new orders stay in the order queue and apply when the current order ends.
- Drag-box selection looks only at the units.dat unit box size and the sprite position, not at images.dat Clickable.

**Caveats**

- Setting the InBuilding (0x00000020) bit at will without a real building load link makes the firing path read a wrong building reference and crashes the game.
- Turning on only the InAir (0x00000004) bit for a ground obstacle or ground unit does not remove its existing blocking of ground movement automatically; it is removed through a separate path such as shrinking the collision box and reapplying the position.
- Writing the Cloaked (0x00000200) and RequiresDetection (0x00000100) bits directly does not hide every unit's appearance or block clicking, dragging and control group assignment entirely.
- The Invincible (0x04000000) bit alone does not block every map damage and removal path; direct damage calculations handle invincibility, shield absorption and the HP floor separately.
- Some bits such as NoBrkCodeStart (0x00002000) are updated by the engine at any time during iscript and order progress.
- Command · Bring conditions count units in training · construction for At most, and only completed units for At least · Exactly (the same goes for computer players).

**Uses**

- Combines NoCollide (0x00200000) with movement and overlap flags to control clearing temporary jams, easing nearby stalls when creating display units, and knockback position effect conditions.
- Toggles the Invincible (0x04000000) bit to match boss and guardian kill events, temporary protection and per-difficulty unit state adjustments.
- Detects the off transition of NoBrkCodeStart (0x00002000) (on in the previous frame → off now) to detect the end of an attack only once per unit.
- Uses the SpeedUpgrade (0x10000000) and CooldownUpgrade (0x20000000) bits to adjust the movement and attack speed of specific units independently of player upgrades.
- Combines CloakingForFree (0x00000800) and cloaking bits to make cloaking without energy cost or custom energy-draining cloaking.

<a id="cunit-4d"></a>

## Main Order ID

`0x59CCF5` · 1B × 1700 · RW

Holds the Order ID (0–188) of the main order the unit is currently carrying out. A value of 0 means the death (Die) state. It is used as a basis for controlling unit behavior, switching animations and checking survival.

**Behavior**

- When unit creation completes, the unit gets its initial order from Units.dat (Human Init Action or Computer Init Action) depending on whether the owner is a human or a computer. After that order ends, it returns to the default idle order (Idle Order) through the order queue and AI decisions.
- When a queued order becomes the current main order, Main Order State is reset to 0 and the previous animation's end handling follows.
- On death, Main Order ID first changes to 0 (Die). After the death animation and cleanup, the Sprite pointer later becomes 0 and the slot is reclaimed to the free list. Entry into death and actual slot reclamation happen at different times.
- Right-click input branches by unit type and target into stop cleanup, replacement with an attack order, storing a building rally point, or queuing a normal order.
- Some secondary orders and attached unit orders read the main order of Order Target Unit or the parent unit, not their own, to decide whether to continue.
- Unit movement, state and main order updates run before trigger evaluation every frame, so the value a trigger reads is the state after that frame's update.
- A worker's resource-carry overlay (images 397–404) is attached in harvest orders 81–83 · 85–87, using the base image when the carried amount is 8 or more and the next-numbered image when it is below 8.
- The warp-in order (174) removes all existing images and creates only a new main image when it starts, so the status overlays that were attached disappear.
- Order 150 writes the units.dat elevation value straight back to the sprite elevation (CSprite+0x0D).
- Making a unit whose units.dat Computer AI Idle is order 26 computer-owned sends it down the failure branch because its order position is (0,0), so the air shadow Y offset changes to 7 (ground height) and order 150 runs.
- A spell order rechecks every 9 frames, but while the facing is outside the allowed angle it rechecks every frame until the turn is done.

**Caveats**

- Writing Main Order ID=41, Main Order State=0 and Order Signal=4 together to an air unit held in place every frame by Halt crashes the game when the order runs.
- Trying to transform into an out-of-range Unit Type of 228 or higher with a transform order crashes the game. The range is 0–227.
- When only the local selection array is forcibly changed to show a selection circle and status panel, player input such as right-click or stop does not reach that unit's Main Order ID.
- Death order 0 (Die) can last several frames, so use Uniqueness Identifier or removal from a managed set as well to prevent duplicate handling. Death can be canceled only on some paths before the unit moves to the dying list; melee attacks, Remove Timer expiry, burning buildings, RemoveUnit and the like cannot be undone.
- Right after a normal removal, the unit slot is not reused within the same frame. Cutting the Sprite pointer to 0 in the death (0) state makes only the unit slot get reclaimed at once on the next frame, while the sprite remains.
- During Zerg morphing, Unit Type keeps its old value for a while, so orders can be issued twice unless the main order, state and build queue are checked together.
- The Move order (6) reads the order position (CUnit+0x58) only when the order state (CUnit+0x4E) is 0, so to change the destination while moving, CUnit+0x4E must also be written to 0. It takes effect up to 9 frames later.
- Killing a unit by writing 0 (Die) to this field directly puts it through death processing with HP remaining, and Deaths does not go up.

**Uses**

- Survival/death checks and one-time death events: checks Main Order ID 0 together with Uniqueness Identifier or a managed set to run kill rewards, hero revival and reference cleanup only once per unit.
- Custom skills and input detection: combines specific spell order IDs with Order Coordinates and Order Target Unit to implement custom skill casting, gather/return bonus settlement, heal target checks and building placement coordinate input.
- Slot reuse for mass dot and sprite effects: after KillUnit, at the moment the main order is 0, cuts the Sprite pointer to 0 so the unit slot is reclaimed at once while only the sprite stays on screen.
- Appearance reset and cinematic effects: gives specific orders such as warp-in, construction, landing and nuke launch to control sprite re-creation, tileset-dependent frame updates and the progress of effect stages.
- Order-based behavior separation: uses initial and idle order settings or the split between order entry and holding states to control decoration unit creation and movement, defensive behavior and computer burrow orders.

<a id="eud-6651c0"></a>

## Orders.dat - Keep Target When Disabled

`0x6651C0` · 1B × 189 · RW

<a id="cunit-5c"></a>

## Order Target Unit

`0x59CD04` · 4B × 1700 · RW

Holds the CUnit pointer of the target unit the current main order is aiming at. Used as the target reference for attacks, gathering, healing, transport, following and spellcasting; 0 when there is no target.

**Behavior**

- When the order timer update settles the real attack target, Order Target Unit is filled with the target pointer. It is managed separately from Auto-Target Unit, which is for returning fire.
- If a building has a rally unit (Rally Unit) set, newly produced units get a follow order with that unit as Order Target Unit.
- External child units of Carriers and Reavers take over the parent's target pointer on an attack request. Secondary orders and transport orders check the target pointer's validity and the other unit's main order, then keep their state or clear the target pointer.
- When alliance settings change, the engine rechecks whether Order Target Unit of every unit in that player's unit list is still a valid attack target, and clears it to 0 if not.
- An alliance packet that changes only bits of empty player slots with no units does not reset target pointers aimed at other players in combat.
- The engine reads this field both when it requests the attack animation and in the frame it actually fires, so if it changes in between, the bullet goes to the target of the firing frame.
- Secondary order 68 keeps the yellow glow while the target in this field is running order 66 (shield recharge), and otherwise shows the glow for 2 frames, clears this field to 0 and returns to the original graphic.
- Automatic target search while idle looks out to the units.dat target acquisition range × 32 pixels (for AI units, the larger of that and the sight range), and the actual firing distance is judged separately by the weapons.dat max range.

**Caveats**

- It is a raw memory pointer, so the target unit's fields are read after checking whether it is 0 and whether the unit is active and alive, converting it to EPD when needed.
- Even when Order Target Unit is set directly as a spell target, the spell runs only if the real range and casting conditions are met.
- Moving only a Bunker with MoveUnit leaves the coordinates and firing range of the infantry inside at the starting point, so their fire at targets goes wrong.
- For units with special creation flags, automatic target selection changes too, not just collision.

**Uses**

- Looking up combat, healing and gathering targets: reads Order Target Unit at attack cooldown or heal/gather order transitions to implement knockback, damage exchange by comparing both sides' HP, heal target HP lookups, and resource pile remaining amount and bonus settlement.
- Target-based attack patterns: reads the coordinates of the aimed target to implement directional bullet patterns, Lurker attack target assignment and focused targeting for formations.
- Friendly fire prevention: checks the target unit's owner and, if it may not be attacked, gives a cooldown to suppress firing.

<a id="cunit-11b"></a>

## Storm Timer

`0x59CDC3` · 1B × 1700 · RW

A timer that keeps a unit hit by Psionic Storm from taking duplicate damage.

**Behavior**

- It works as a per-unit duplicate damage suppression timer and is separate from the lifetime of Psionic Storm field effects remaining on the map.
- For a unit hit by Psionic Storm, this value becomes 1 when it is 0, and it returns to 0 at that unit's next 8-frame cycle (1–8 frames later).
- The Psionic Storm bullet deals damage on every frame where its remaining time is a multiple of 7, the frame where the remaining time reaches 0 deals the last damage, and the bullet disappears on the next frame.

**Caveats**

- It is not the field that controls the duration of the storm field itself. Irradiate (+0x118), Stasis (+0x119) and Plague (+0x11A) timers sit next to it in the same DWORD, so DWORD writes need mask operations.
