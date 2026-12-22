# Sending a Homing Shot Back Into Its Shooter

## What the video shows
Two Dragoons stand 224 pixels apart on flat ground. Left A belongs to P1, right B belongs to P2, and B never fires a single shot. The Protoss marker on the floor between them is the centre pad that shows the reflect timing. The first line at the bottom shows the shot state, both Dragoons' shields and the active bullet count. The video lets the first shot land on B, resets, then sends the second and third shots back into A right after they pass the centre.

- `[J]` **Fire**: A fires one blue shot at B. With nothing else pressed the shot hits B and only B's shield goes `80 → 60`. Both shields are topped up before every shot.
- `[K]` **Reflect Mid-Flight**: Press it after the shot passes the centre pad and the same shot turns where it is, flies back to A and explodes. This time only A's shield goes `80 → 60` and B is untouched. The active bullet count stays `0 → 1 → 0` from start to finish. It is ignored right after launch, after impact and when no shot is out.
- `[L]` **Reset**: If a swap is in progress or a shot is still alive, it waits for them to finish, then tops up shields and hit points and puts the weapon rows back.

## Concepts
```
 One frame ── unit update → bullet update → triggers

 T    triggers  unlink A and B from the active list · A's Sprite ⇄ B's Sprite
 T+1  units     A and B are skipped (nobody moves the crossed sprites)
      bullets   target is still B → reads the coordinates of B's Sprite (= A's sprite)
                → move target and waypoint = A's spot
      triggers  sprites back · active list restored
                in-place MoveUnit(B) → shot's target = 0  (keeps flying to its last destination)
                in-place MoveUnit(A) → shot's source = 0  (the splash no longer skips A)
 T+2~ bullets   no target → moving state, straight to A's spot → explosion 2 → only A's shield drops
```

### ① A homing shot reads coordinates from its target's sprite
→ Concept card: [Weapon behaviors and spell-order attacks](concepts/spell-weapons.md)

The Dragoon's weapon, Phase Disruptor (weapon `66`), has [Weapons.dat - Behavior](reference.md#eud-656670) `1` (follow target).
- On every bullet update, a flying shot whose target is alive and which has not missed follows the target unit's [Sprite](reference.md#cunit-0c) and reads that sprite's coordinates. If they changed, it writes them straight into the shot's [moveTargetX](reference.md#cbullet-10) and [nextWaypointX](reference.md#cbullet-18). The tracked [target](reference.md#cbullet-5c) and [targetX](reference.md#cbullet-58) are kept apart from the move destination.
- A frame runs unit update → bullet update → triggers. So a pointer the triggers changed at T is read exactly once by the bullet update at T+1. If B's sprite slot holds A's sprite during that one read, the shot still carries B as its target but writes A's coordinates as its destination.

### ② Rest both units for one pass and cross their sprites
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

If the two units got a unit update while crossed, B's animation and movement handling would drive A's sprite. So both are taken out of the active list for one pass by joining their neighbours through [Previous Unit](reference.md#cunit-00) and [Next Unit](reference.md#cunit-04). Drawing walks a separate sprite list, so both sprites keep showing exactly where they were.
- The head, [First Unit Pointer](reference.md#eud-628430), is writable, but the global that points at the tail is not. New units are inserted right behind the head, so the first Supply Depot created stays the head and the second stays the tail. A and B are always middle nodes between them, and they go back in right behind the head as well, so neither the head nor the tail ever changes.
- The swap only happens when two units of the same type are alive, not hidden, hold different sprites and are both middle nodes. When the engine next runs, every sprite has exactly one owner.

```eps
// T: after checking alive, same type, different sprites and middle nodes (checks omitted)
function beginReflectSwap(shooter, target) {
    var sa = dwread(shooter + 0x0C);
    var sb = dwread(target + 0x0C);
    unlinkActive(shooter);                  // join the neighbours, clear its own links
    unlinkActive(target);
    dwwrite(shooter + 0x0C, sb);            // A ⇄ B Sprite
    dwwrite(target + 0x0C, sa);
    swapArmed = 1;                          // always undone first on the next trigger pass
    return 1;
}
```

### ③ Two in-place MoveUnit calls — cutting the tracking and the shooter exemption
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

The trigger pass at T+1 puts the sprite pointers back first and re-inserts both units behind the head. It then calls `MoveUnit` in place on B, then on A.
- Before moving a unit that is not a landed building, `MoveUnit` walks the active bullet list. A shot whose [target](reference.md#cbullet-5c) is that unit keeps the unit's current coordinates in [targetX](reference.md#cbullet-58) and loses its target. A shot whose [source](reference.md#cbullet-64) is that unit loses its source. The shot's move destination is never written, and this cleanup runs even when the destination equals the current spot.
- On the next bullet update, a homing shot with no target switches its [state](reference.md#cbullet-4d) to the moving state. That switch does not touch the move destination either, so the shot keeps flying to A's spot written at T+1 and explodes the moment it arrives.
- Explosion `2` (radial splash) searches around the shot's own sprite coordinates and skips only the unit equal to its source. With the source cleared, A is hit. The damage is computed from the shot's [player](reference.md#cbullet-4c) (P1), and explosion `2` does not check who owns the unit it hits, so P1's own A takes it.
- Each unit is isolated. A 4×4 box centred on its exact coordinates serves as both source and destination (the centre is the current spot), type and owner pick exactly one unit, and A and B use different locations. The completed bit (`0x1`) of [Status Flags](reference.md#cunit-dc) is cleared for this call only. Only the final order reset inside `MoveUnit` is skipped, so both units stay in [Nothing 2 (Normal)](reference.md#dat-orders-23).

```eps
// T+1: Sprite back → re-insert behind the head → detachInPlace(B) → detachInPlace(A)
function detachInPlace(u, loc) {
    var x = wread(u + 0x28);
    var y = wread(u + 0x2A);
    var uid = wread(u + 0x64);
    var owner = bread(u + 0x4C);
    setloc(loc, x - 2, y - 2, x + 2, y + 2);                   // centre = current spot
    var flags = dwread(u + 0xDC);
    dwwrite(u + 0xDC, flags & (0xFFFFFFFF - FLAG_COMPLETED));  // skip the order reset
    MoveUnit(1, uid, owner, loc, loc);                         // one unit by type, owner, box
    dwwrite(u + 0xDC, dwread(u + 0xDC) | FLAG_COMPLETED);
    if (wread(u + 0x28) != x || wread(u + 0x2A) != y) return 0;
    return 1;
}
```

### ④ Weapon tuning for a one-shot stage
→ Concept card: [flingy](concepts/flingy.md)

The stock Phase Disruptor has range 128, no splash, and its shot flies 66 pixels per frame, leaving no window to step in. The control shot and the reflected shot use exactly the same values below, written on `[J]` and restored as soon as [Bullet Pool In-Use Count](reference.md#eud-64debc) returns to 0.
- [Weapons.dat - Maximum Range](reference.md#eud-657470) `256`: A shoots B 224 pixels away without walking.
- [Weapons.dat - Effect](reference.md#eud-6566f8) `2`, with [Weapons.dat - Splash Inner Radius](reference.md#eud-656888), [Weapons.dat - Splash Middle Radius](reference.md#eud-6570c8) and [Weapons.dat - Splash Outer Radius](reference.md#eud-657780) all `32`: the returned shot hits around A even without a target.
- [Weapons.dat - Cooldown](reference.md#eud-656fb8) `180`: blocks a second shot. A is switched to [Nothing 2 (Normal)](reference.md#dat-orders-23) as soon as the shot exists.
- [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) `1024` on flingy `159` (4 pixels per frame): 224 pixels take about 56 frames, leaving room to press at the centre.
- Target flags `3`, homing `1`, [Weapons.dat - Remove After](reference.md#eud-657040) `255`, [Weapons.dat - Graphics](reference.md#eud-656ca8) `159` and [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) `127` stay stock. The shot's movement type is `1`, so the turn value applies at half strength: it turns 63 per frame and faces the other way within 3 frames. Missile-band flingies (`141`–`171`) add `+1` to the shot's [turnRadius](reference.md#cbullet-22) each time they re-aim, but wrapping from `127` to 0 takes 129 of them and this flight ends within about 70 frames.

### Judging — is it the same single shot?
The bullet structure cannot be read directly from the map, so only the values below decide it. Timing is also counted in frames since launch: `[K]` is accepted from 8 frames after launch, and the shot counts as past the centre after about 30 frames.
- [Bullet Pool In-Use Count](reference.md#eud-64debc) goes `0 → 1 → 0` with a maximum of 1. B's [Ground Weapon Cooldown](reference.md#cunit-55) never rises.
- A's and B's [Position X](reference.md#cunit-28) and Y never leave their spawn point by a single pixel, and [Player ID](reference.md#cunit-4c), [Unit Type](reference.md#cunit-64) and the original sprite pointers stay the same. [Shield Points](reference.md#cunit-60) drop only on B for the control shot and only on A for the reflected shot.

## Caveats
- **T and T+1 must be two consecutive frames.** Run the triggers every frame with hyper triggers ([Trigger Execution Timer (Hyper triggers)](reference.md#eud-6509a0) = `0`). The crossing must span exactly one bullet update, and the sprite pointers are always put back first on the next trigger pass.
- **Hold the head and tail with separate anchors.** The engine only fixes the head slot when the removed unit is the head, and the tail cannot be fixed through EUD. Create two invincible off-screen Supply Depots first, and refuse the swap if A or B is the head or the tail.
- **An in-place `MoveUnit` cuts every related reference.** Tracking on every shot aimed at either unit, the source on every shot either unit fired, and other units' slots pointing at them are all cleared together. Use it only on a dedicated stage with a single shot. It is not a general interceptor that picks one shot out of many.
- **The returned shot goes to A's spot at T+1.** Its target is gone, so if A moves in the meantime the shot does not follow and explodes on the empty spot. Keep other units out of the 32-pixel splash radius.
- **Too late and it hits as usual.** Once the shot has reached B and entered its explosion phase, a swap no longer makes it re-read a destination. `[K]` after impact is ignored.
- **The weapon rows are global.** The tuned values apply to every Dragoon shot on the map. Put them back as soon as the shot is gone; `[L]` waits for the swap and the shot to finish and checks again.
- **In multiplayer, every player must make the same writes on the same frame.** The active list, the sprite pointers and the weapon rows are all synced state. The video's keys read the local key state, so they are only correct on a single-player map. → Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)
