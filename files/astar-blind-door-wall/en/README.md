# Door Wall That Traps Units Beside an Open Detour

## What the video shows
Two lanes of five Marines each head for a goal on the right.

- In the top lane a Missile Turret blocks the way, and the Marines go around it to the north to reach the goal (`Top Turret Goal 5/5`). In the bottom lane two doors block the passage with a wide detour open to the south, but the Marines walk straight to the doors and get stuck (`Trapped 5/5`, `Goal 0/5`).
- With `[J]` the doors open and the Marines walk straight through to the goal (`Bottom Door OPEN`, `Goal 5/5`).
- `[K]` destructible doors: attack-moving Marines ignore the detour, crowd in front of the doors and shoot them down (`Doors Broken`).

## Concepts
```
 ① Pathfinding blind spot ── path search and every re-search stage drop doors (205–208) from obstacles
        │                     even with an open detour beside them, only the straight path through the door is computed
        ▼ when units actually move
 ② Solid real collision   ── movement collision and corner sliding treat the door as a plain wall
        │                     units stop and get stuck in front; one no-collide bit opens and closes it
        ▼
 ③ Creating and breaking  ── unlock the creation flag to make doors by trigger; with invincibility off, attack-move goes straight in and breaks them
```

### ① Pathfinding blind spot — path calculation treats doors as open ground
When the engine builds a path it filters obstacles, and when it steers around nearby units it gathers what to avoid. Both places unconditionally drop a unit from the obstacles if its [Unit Type](reference.md#cunit-64) is `205`–`208` (the door family). The same holds when the door is named as the blocking unit, and even in the final re-search stage that scans every unit again.
- So the first path and every re-search path are the straight shortest route through the door.
- With ordinary buildings or force-field walls, pathfinding finds the detour right away. The Missile Turret in the top lane of the video is this control case.

### ② Solid real collision — units stop at the door, and one bit opens it
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md), [Unit collision boxes and building footprints](concepts/collision-box.md)

The actual movement collision check and the corner-sliding check do not go through the door exception. A closed door blocks like any solid obstacle.
- If the passage is sealed with no gaps, re-search still cannot see the door, so troops never fall back to the detour and pile up in front of it.
- Setting the door's [Status Flags](reference.md#cunit-dc) `0x200000` (bit 21, no collide) lets units through from that moment; clearing it blocks them again.
- Set the door's collision box, [Units.dat - Unit Dimensions](reference.md#eud-6617c8), to `halfW, halfH, halfW-1, halfH-1` so it touches the passage walls and neighboring doors with no gaps. The demo function clamps the half sizes to 8–64.

```eps
function setDoorOpen(u, open) {
    if (bread(u + 0x4D) == 0 || dwread(u + 0x0C) == 0) return 0; // live units only
    if (wread(u + 0x64) != DOOR_UID) return 0;                    // doors (205) only
    if (open != 0) {
        dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x200000);   // no collide: open
    } else {
        dwwrite(u + 0xDC, dwread(u + 0xDC) & 0xFFDFFFFF); // solid: closed
    }
    return 1;
}
```

### ③ Creating and breaking — make doors by trigger, and break through with invincibility off
The stock door `205` has [Units.dat - Staredit Availability Flags](reference.md#eud-661518) `0x20`, so the creation bit is off and `CreateUnit` refuses it. Set the value to `0x1CF` to turn on the `0x2` bit.
- A trigger `CreateUnit` skips the map loader step that forces doors to neutral P12, so doors can be created owned by P1–P8. Check that creation worked by seeing whether [First Empty Unit](reference.md#eud-628438) changed.
- HP goes into [Units.dat - Max HP](reference.md#eud-662350) as `hp × 256`. `hp` must be 1 or more.
- With [Units.dat - Advanced Flags](reference.md#eud-664080) `0x20000000` (invincible) the door is an unbreakable gate; with `0` it is a destructible barricade.
- Doors cannot be selected with the mouse, but auto-targeting and weapon hit checks work on them normally. With invincibility off and [Units.dat - Size Class](reference.md#eud-662180) set to `3` (large), [Attack Move](reference.md#dat-orders-14) troops drop the detour, go straight for the door and break it with normal damage. With the stock size class (independent), each hit only does the 0.5 minimum.

## Caveats
- **Door type fields are shared by the whole map.** Changing door `205`'s creation flags, size class, collision box, advanced flags or max HP affects every player's door `205`. To have an invincible gate and a destructible barricade on the same map, split them across different door types among `205`–`208`.
- **Seal the passage with no gaps.** A single door standing on open ground lets units slip around its corner by corner sliding. Place doors so their collision boxes touch the passage walls on both sides or the neighboring door. Briefly turning on the neighboring wall's no-collide bit while placing lets the door sit flush without being pushed aside.
- **Doors cannot be selected and do not show on the minimap.** Handle opening and closing with triggers or a separate button.
- **Reissue orders to units stuck for a long time.** A unit whose move order stopped after hitting the re-search limit in front of a closed door needs a new move order after the door opens to go straight through.
