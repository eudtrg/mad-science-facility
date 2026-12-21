# An Enemy Disruption Web You Can Destroy

## What the video shows
- Six Marines under a stock Disruption Web cannot fire, and the web is invincible, so it cannot be attacked either.
- `[J]` lays down a destructible web owned by the enemy. The Marines still cannot fire, and the on-screen text shows the web's HP.
- `[K]` sends three Wraiths to shoot the web; once destroyed it vanishes without leaving a rock, and the Marines under it start firing at the tanks right away.

## Concepts
```
 P12 player list (cell 11 of firstPlayerUnit)
   … ⇄ [sentinel: P12 web, off-screen corner, invincible] ⇄ [P2 web: not invincible · air · Large] ⇄ …
                                                                │
 ① Aura every frame ── with at least one P12 web, walks the P12 list checking only for type 105
                       the owner is not checked again → the P2 web also stops ground units under it from firing
 ② Air immunity, AA ── air units ignore the aura, and anti-air weapons shoot the P2 web
 ③ Size class       ── 0 (Independent) → 3 (Large): the fixed 0.5 per hit goes away
 ④ On death         ── it has a previous node (the sentinel), so only its neighbours get linked → firing resumes next frame
```

### ① An aura that ignores the owner — splicing into the P12 list
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)
Every frame, right before running unit orders, the engine first clears every active unit's Disruption Web mark ([Status Flags](reference.md#cunit-dc) `0x8000`). Then, if the number of P12-owned Disruption Webs (`105`) is 1 or more, it walks P12's whole player unit list (cell 11 of [firstPlayerUnit[0..11]](ref:eud-6283f8)). For each node it only checks that the type is `105`; it does not check the owner ([Player ID](reference.md#cunit-4c)) again.
- One P12 sentinel web parked in an off-screen corner keeps the count condition satisfied. The P2-owned web spliced in behind it puts a real fire-blocking mark on ground units inside its collision box (120×80 pixels).
- Splicing: detach the P2 web from its original list through [Previous Player Unit](reference.md#cunit-68) and [Next Player Unit](reference.md#cunit-6c). If it was the head of that list, move the head to the next unit. Then insert it right after the sentinel.

```eps
function spliceWebBehindSentinel(sent, web) {
    unlinkPlayerUnit(web);                   // detach from the P2 list (updates the head if needed)
    const oldNext = dwread(sent + 0x6C);     // sentinel's Next Player Unit
    dwwrite(web + 0x68, sent);               // Previous Player Unit = sentinel
    dwwrite(web + 0x6C, oldNext);
    if (oldNext != 0) dwwrite(oldNext + 0x68, web);
    dwwrite(sent + 0x6C, web);
    return 1;
}
```

### ② Air immunity and anti-air kills — no invincibility, air unit
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)
The aura skips units with the air mark ([Status Flags](reference.md#cunit-dc) `0x4`) on, so friendly air units are unaffected by the web. The P2 web, on the other hand, is owned by P2, has invincibility off and counts as an air unit, so anti-air weapons such as a Wraith's air-to-air missiles or Marines outside the web aim at it and hit it normally.
- Set the Disruption Web (`105`) [Units.dat - Advanced Flags](reference.md#eud-664080) to `0x00000004` (air only). It loses invincibility, is not pushed around on the ground, and takes anti-air hits.
- Set [Units.dat - Staredit Availability Flags](reference.md#eud-661518) to `0x1CF` so `CreateUnit` can make it.
- Each time a web is laid, clear invincibility (`0x04000000`) in its Status Flags and write `HP × 256` to [HP](reference.md#cunit-08) (stock maximum 800 or less) and `0` (never expires) or a lifetime in frames to [Remove Timer](reference.md#cunit-110).

```eps
// Disruption Web (105) cells in the global Units.dat tables
wwrite(0x661518 + 105 * 2, 0x1CF);   // Staredit Availability Flags: allow CreateUnit
dwwrite(0x664080 + 105 * 4, 0x4);    // Advanced Flags: air only, no invincibility
bwrite(0x662180 + 105, 3);           // Size Class: Large
// One P2 web that was laid down
dwwrite(web + 0xDC, dwread(web + 0xDC) & 0xFBFFFFFF);  // Status Flags: invincibility off
dwwrite(web + 0x08, hp * 256);                         // HP
wwrite(web + 0x110, duration);                         // Remove Timer
```

### ③ Removing the fixed 0.5 per hit — Large size class
→ Concept card: [Damage multipliers, armor and upgrades](concepts/damage-armor.md)
The stock Disruption Web has a [Units.dat - Size Class](reference.md#eud-662180) of `0` (Independent). In the engine's damage multiplier table, the size `0` column is `0` for every damage type, so even with invincibility off, each hit is stuck at the minimum `0.5`. Changing the size class to `3` (Large) lets explosive and normal weapons deal 100% damage, so its HP can be designed like a real target.

### ④ List cleanup on death — safe because it sits behind the sentinel
Being destroyed in combat, running out its Remove Timer and being removed with `RemoveUnitAt` all go through the same player-list detach. That detach links the previous and next nodes to each other when there is a previous node, and for the head it only compares against the head of its owner's list.
- If the P2 web is always attached behind the P12 sentinel (a spot with a previous node), however it dies, the P12 head never points at a freed slot and the web leaves the list safely.
- The next frame's aura reset clears the web mark, so the ground units under it fire again right away.

## Caveats
- **Always keep the sentinel in front of the P2 web.** If the P2 web sits at the very front of the P12 list (Previous Player Unit `0`) or the corner sentinel disappears, a freed slot stays at the head of the list on death and crashes the game, or the P12 web count drops to 0 and the aura turns off. Fix the sentinel in an off-screen corner, invincible with Remove Timer `0`, and only ever insert right behind it.
- **The dat cells you change are shared by every player's Disruption Webs.** Changing Staredit Availability Flags, Advanced Flags and Size Class also turns off the type's built-in invincibility. Turn on `0x04000000` (invincible) in Status Flags right after creating the corner sentinel or any web meant to act like stock. Every client runs this in the same frame.
- **A spliced web is not caught by global trigger `KillUnit` or `RemoveUnit`.** It has left the P2 list. To remove it with triggers, use the location-based `KillUnitAt` or `RemoveUnitAt`. Do not call `GiveUnits` on a spliced web directly; detach it from the list first if needed.
- **No default HP bar shows over the web.** The Disruption Web sprite (`503`) has a health bar length of `0` (read-only). On the other hand, its iscript (`374`) declares only init and death animations, so it vanishes cleanly without a rock when destroyed.
