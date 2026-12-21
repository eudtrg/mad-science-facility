# Overclocking a Single Unit

## What the video shows
- Two Zealots each head for an enemy Bunker. The top one is stock; the bottom one uses this technique. The bottom one runs there twice as fast and slashes three times as fast, so its Bunker's HP drops much faster.
- When the dummy links are cut, both Zealots go back to the same speed at once.
- Next, two Barracks train Marines. The right Barracks' production timer drops three times as fast, so its Marines pile up much faster. The on-screen text shows the per-frame drop in cooldown and production timer, plus HP and Marine counts.

## Concepts
```
                     target unit (Zealot · Barracks)
          ▲ Sub Unit       ▲ Sub Unit          ▲ Sub Unit (only while moving)
       dummy A1         dummy A2            hidden dummy (infantry in a Bunker)
       incomplete · invincible · Nothing 2

 ① Incomplete dummy ── the move step skips it; the order, cooldown and animation steps run its Sub Unit once more
        │              k dummies → (k + 1)×
        ▼
 ② Signal copy      ── OR animation done signals that landed on dummies into the target
        │
        ▼
 ③ Hidden dummy     ── the hidden-list pass runs only the target's movement once more → 2× movement

 Unlink (Sub Unit = 0) ── back to 1× immediately, nothing left over
```

### ① Incomplete dummy — runs the target's frame once more
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md) · [Unit status and advanced flags](concepts/unit-flags.md)

The move-snap step of unit processing skips any unit whose completed bit (`0x01`) in [Status Flags](reference.md#cunit-dc) is off. But the order, cooldown and animation steps do not check the completed bit, and go on to run the unit that [Sub Unit](reference.md#cunit-70) points to once more.
- Writing the target itself into a dummy's Sub Unit gives the target an extra tick every frame. With k dummies, production, research, weapon cooldown, orders and animation run `(k + 1)`× faster. The demo uses 2 dummies for 3×.
- Use a unit that does not attack as the dummy (a Terran Civilian in the demo). Clear its completed bit, set `0x04000000` (invincible), and pin both [Main Order ID](reference.md#cunit-4d) and [Secondary Order ID](reference.md#cunit-a6) to [Nothing 2 (Normal)](reference.md#dat-orders-23).
- Create the dummies **after** the target. New units are inserted near the front of the active list and run before the target. The target then rewrites its own vision later in the vision step, so no vision side effect remains.
- Clearing Sub Unit to `0` returns it to 1× that instant. Nothing is left over.

```eps
// Set a dummy created after the target to incomplete, invincible, idle, then link it
function initActiveDummy(dummy) {
    dwwrite(dummy + 0xDC, (dwread(dummy + 0xDC) & 0xFFFFFFFE) | 0x04000000);
    bwrite(dummy + 0x4D, 23); // Nothing 2 (Normal)
    bwrite(dummy + 0xA6, 23);
}
dwwrite(dummy + 0x70, target); // link: the target runs an extra tick
dwwrite(dummy + 0x70, 0);      // unlink: back to 1× at once
```

### ② Signal copy — keeps attack and move transitions from stalling
→ Concept card: [Images and iscript](concepts/iscript.md)

During the extra pass through a dummy, the order signal (`sigorder`) sent by the target's animation script can end up in the dummy's [Order Signal](reference.md#cunit-4f). The target waits for this signal to switch between attacking and moving, so every frame OR the dummies' Order Signal into the target's and clear the dummies' to `0`.

### ③ Hidden dummy — doubles movement speed only
→ Concept card: [Current order](concepts/current-order.md)

Loading an infantry dummy (a Firebat, for example) into a corner Bunker with [Move/Enter Transport](reference.md#dat-orders-92) puts it in the hidden list. Hidden-unit processing runs separately and steps the movement state of the target this dummy's Sub Unit points to one more time. So only movement speed doubles.
- Link it only while the target is actually moving: when the target's order is [Ignore (Normal)](reference.md#dat-orders-6) (move) or [Attack Move](reference.md#dat-orders-14), or [Attack Unit (Normal)](reference.md#dat-orders-10) with [Ground Weapon Cooldown](reference.md#cunit-55) at `0` and `0x02` (moving) set in [Movement Flags](reference.md#cunit-20).
- Check `0x60` in the dummy's Status Flags to see whether it is really loaded. At all other times, and when the target dies, clear Sub Unit to `0`.

```eps
// Link the hidden dummy only while the target is moving
const ord = bread(target + 0x4D);
const moving = bread(target + 0x20) & 0x02;
if (ord == 6 || ord == 14 || (ord == 10 && bread(target + 0x55) == 0 && moving != 0))
    dwwrite(hidDummy + 0x70, target);
else
    dwwrite(hidDummy + 0x70, 0);
```

## Caveats
- **If the target dies while linked, the game crashes.** The Die order runs several times in the same frame. Keep the target invincible, or cut every dummy link before its HP reaches 0.
- **Link the hidden dummy only during movement.** While linked, the target's [Guard (Player)](reference.md#dat-orders-3), [Guard (Subunit)](reference.md#dat-orders-4), [Attack (Subunit)](reference.md#dat-orders-22) and [Move/Enter Transport](reference.md#dat-orders-92) orders turn into [Nothing 2 (Normal)](reference.md#dat-orders-23) or [Guard (Bunker)](reference.md#dat-orders-5). Keep it linked in combat too and attack speed jumps to 4×.
- **Do not use it on units with turrets.** For units like Siege Tanks and Goliaths whose body already has its own turret as Sub Unit, turret position syncing can go wrong. Use it on single-body units.
- **It has to run every frame.** Signal copying and linking/unlinking the hidden dummy happen each frame, so use it with hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`).
