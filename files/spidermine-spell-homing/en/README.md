# Spider Mines That Chase Targets with Spell Warheads

## What the video shows
- A Spider Mine leaves the beacon launch point on the left, chases the Zerglings at the top, and on contact Psionic Storm goes off and wipes out all six.
- With the warhead switched to Stasis, the three Dragoons at the bottom freeze at once.
- The on-screen text is the detonation count, Zerglings left and Dragoons frozen. You can try it yourself with `[Q]` storm warhead, `[W]` stasis warhead, `[E]` launch mine and `[R]` reset targets.

## Concepts
```
 ① Warhead slot    ── turn off weapon targeting on the Move&Attack (Scarab) order and set its weapon to the warhead
        │
        ▼ set the mine's current order to 65
 ② Fast chase      ── 16 pixels per frame, collision ignored for the first 7 frames, 90-frame lifetime
        │
        ▼ on reaching 25 pixels
 ③ Blast and self-destruct ── castspell in the contact animation casts the order's weapon, then it self-destructs next frame
```

### ① Warhead slot — the weapon entry of the scarab chase order
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

No stock unit reads the weapon entry of order 65, [Move&Attack (Scarab)](reference.md#dat-orders-65). Stock scarabs have weapon `82` baked into their contact animation and never read this order's weapon entry, and normal Spider Mines only use [Script (Spider Mine)](reference.md#dat-orders-20). So changing it leaves both stock units as they were.
- Set entry 65 of [Orders.dat - Use Weapon Targeting](reference.md#eud-664b00) to `0` (stock `1`).
- Write the warhead weapon number to entry 65 of [Orders.dat - Targeting](reference.md#eud-665880) (stock `130`): storm `84`, stasis `83`, EMP `33`, Ensnare `58`, Plague `60`, Maelstrom `108`, Lockdown `32` and so on.
- Entry 65 of [Orders.dat - Energy Technology](reference.md#eud-664e00) must stay at stock `44` (no tech). Do not write it; only check that it is above `43`.

Changing this one byte at runtime changes the warhead from the next launch. It only touches order table and unit fields, all synced, so multiplayer games do not desync.

```eps
function setWarheadWeapon(w) {
    if (bread(0x664E00 + 65) <= 43) return 0;   // Energy Technology must be "no tech"
    bwrite(0x664B00 + 65, 0);                   // Use Weapon Targeting off
    bwrite(0x665880 + 65, w);                   // Targeting: warhead weapon
    return 1;
}
```

### ② Fast chase — give the mine order 65
→ Concept card: [Current order](concepts/current-order.md)

On a live Spider Mine that has not burrowed yet, write the target to [Order Target Unit](reference.md#cunit-5c), clear [Order Signal](reference.md#cunit-4f) and [Main Order State](reference.md#cunit-4e) to `0`, then set [Main Order ID](reference.md#cunit-4d) to `65`. To fire at a point, leave the target at `0` and write the position to [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a).
- In state `0` it sets a 90-frame lifetime, ignore-collision ([Status Flags](reference.md#cunit-dc) `0x200000`) and a 7-frame timer, then moves to state `2`.
- State `2` goes straight to state `3` even with the timer still running, so right after launch it chases at 16 pixels per frame while ignoring collision. After 7 frames only the ignore-collision is lifted.
- Once within the 25-pixel contact distance (half of the 50 inner radius of the Spider Mine's ground weapon `6`), it runs its contact animation (`Anim 13`) without clearing the target pointer and moves to state `6`.

```eps
function launchSpellMine(mine, target) {
    dwwrite(mine + 0x5C, target);   // Order Target Unit
    bwrite(mine + 0x4F, 0);         // Order Signal
    bwrite(mine + 0x4E, 0);         // Main Order State
    bwrite(mine + 0x4D, 65);        // Main Order ID: Move&Attack (Scarab)
}
```

### ③ Blast and self-destruct — skips cast checks and creates the bullet
The Spider Mine's contact animation raises `sigorder 1` right after `castspell`, so it self-destructs in state `6` on the next frame.
- `castspell` runs the can-cast check with the weapon in entry 65 of [Orders.dat - Targeting](reference.md#eud-665880). With Use Weapon Targeting at `0` and Energy Technology at `44`, it skips the target flags, tech research and energy checks entirely and creates the bullet.
- If the target is alive, [Order Target Unit](reference.md#cunit-5c) is passed straight to the bullet, so both area and single-target spells land centered on the target. The scarab (`82`) and nuke (`31`) detonate at the mine's position.
- If the target dies mid-chase, the engine clears only the target pointer to `0` and leaves the last movement position. The mine arrives there, sets off area spells and self-destructs.
- Because the mine self-destructs the frame after detonating, the bullet's attacker pointer is cleared to `0`. So weapons that need an attacker (`57` Broodlings, `61` Consume) do not go off.
- The Spider Mine's main image, shadow and self-destruct overlay either have every animation order 65 calls or have the extra calls blocked, so no rock appears.

## Caveats
- **Order table entries are shared by the whole map.** They apply to order 65 for every player. Stock scarabs and normal Spider Mine explosions are unaffected, but while Use Weapon Targeting is `0`, a target chased with order 65 is not released automatically even if it becomes friendly through an ownership transfer or alliance change, and computer AI units may classify targets differently. Restore both entries to stock `1` and `130` when done.
- **Choose warhead weapons carefully.** Area-blast warheads are `84` storm, `83` stasis, `33` EMP, `58` Ensnare, `60` Plague, `108` Maelstrom, `59` Dark Swarm, `101` Disruption Web, `82` scarab and `31` nuke; single-target warheads are `32` Lockdown, `34` Irradiate, `56` Parasite, `107` Optical Flare and `30` Yamato. Single-target warheads need the target alive at the moment of detonation.
- **Block weapons that crash or fizzle.** Do not use `105` Mind Control (explosion effect `19`), `106` Feedback (`20`), `55` Scourge with its re-entering self-destruct behavior `6`, `57` Broodlings or `61` Consume. Also filter out weapons with a projectile graphic of 0 and explosion effects `0`, `7`, `14`, `23` and `25` or above.
- **Nearby allies get hit too.** Most area spells such as storm and stasis do not pick sides. The scarab also skips only non-target units of its own owner and hits allied players' units.
- **Launch only unburrowed mines.** Mines already burrowed or burrowing ([Script (Spider Mine)](reference.md#dat-orders-20) in state `2` or later, or [Status Flags](reference.md#cunit-dc) `& 0x810` non-zero) are locked in place. Launch them right after creation, before they burrow.
