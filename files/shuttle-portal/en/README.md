# A Gateway Portal That Exits Under a Moving Shuttle

## What the video shows
- A Gateway and infantry on the left; a Shuttle flying back and forth on the right.
- Before linking (`Link: OFF`), infantry told to enter the Gateway are refused at once and stay on the left.
- After linking (`Link: ON`), Zealots, Marines, Firebats and Zerglings enter the Gateway in turn and pop out below where the Shuttle is currently hovering. The two Medics without the Zerg bit stay on the left to the end.

## Concepts
```
 ① Entrant race bit   ── switch the group flags of the types to let through to Zerg (before creating units)
 ② Link the anchors   ── in one trigger, turn the entrance into a Nydus Canal, write the exit address, turn it back
        │
        ▼ with the enter order given
 ③ Nydus entry        ── the enter order ignores entrance/exit types; it checks only completion, owner, ground and Zerg
        │                 on reaching the entrance, the unit is placed on free ground around the exit's current position
        ▼ when an anchor dies
 ④ Unlink             ── the engine does not clear the partner's link, so a trigger zeroes both sides every frame
```

### ① Entrant race bit — makes Terran and Protoss infantry look Zerg
Nydus entry accepts only Zerg units. In [Units.dat - Group Flags](reference.md#eud-6637a0) for each type to let through, clear the Terran (`0x02`) and Protoss (`0x04`) bits and set the Zerg (`0x01`) bit.

```eps
const UNITS_GROUP_FLAGS = 0x6637A0; // global Units.dat Group Flags table (1 byte per type)

function enablePortalUser(uid) {
    const addr = UNITS_GROUP_FLAGS + uid;
    const orig = bread(addr);
    bwrite(addr, (orig & 0xF9) | 0x01); // clear Terran/Protoss, set Zerg
    return orig;                        // original value, for restoring
}
```

### ② Link the anchors — borrows the Nydus Canal field to store the exit
→ Concept card: [Temporary unit type swap](concepts/type-swap.md)

A Nydus Canal keeps its partner exit's address in the [Resource - Resource Count](reference.md#cunit-d0) slot. Through EUD, this field converts a unit address to a real pointer for reads and writes only while [Unit Type](reference.md#cunit-64) is Nydus Canal (`134`).
- In one trigger, set the entrance's type to `134`, write the exit unit's address to that field, and restore the original type right away. Ordinary buildings and air units become portal anchors.
- If reading it back gives `0`, the link failed. When linking both ways, unlink the first side if the second fails.
- The demo uses a Gateway (`160`) as the entrance and a Shuttle (`69`) as the exit. Barracks (`111`), Factory (`113`), Dropship (`11`) and Overlord (`42`) are safe anchors too.

```eps
function linkPortal(entrance, exit) {
    if (isPortalAlive(entrance) == 0 || isPortalAlive(exit) == 0) return 0;
    if (entrance == exit || isSafePortalAnchor(entrance) == 0) return 0;
    const orig = wread(entrance + 0x64);
    wwrite(entrance + 0x64, 134);       // Unit Type: briefly a Nydus Canal
    dwwrite(entrance + 0xD0, exit);     // write the partner exit address
    const wrote = dwread(entrance + 0xD0);
    wwrite(entrance + 0x64, orig);      // restore within the same trigger
    if (wrote == 0) return 0;
    return 1;
}
```

### ③ Nydus entry — sends the unit to where the exit is now
→ Concept card: [Current order](concepts/current-order.md)

[Enter (Nydus Canal)](reference.md#dat-orders-47) does not check that the entrance and exit are really Nydus Canals. It checks four things:
- Both anchors are completed (`0x01` in [Status Flags](reference.md#cunit-dc)).
- The entrant and the entrance have the same [Player ID](reference.md#cunit-4c). The exit's owner is not checked.
- The entrant is not flying (`0x04` in [Status Flags](reference.md#cunit-dc) is `0`).
- The entrant's type has the Zerg bit `0x01` in [Units.dat - Group Flags](reference.md#eud-6637a0).

When the entrant reaches the entrance and enters [Main Order State](reference.md#cunit-4e) `2`, the exit is read from the entrance's link field and that unit's current position is looked up. The entrant is briefly hidden, placed on free walkable ground found around the exit, and shown again, with the Nydus sound playing at both ends. Even with the Shuttle moving, the unit comes out below where it was at the moment of entry.

When giving the order, put the entrance position in [Order Target X](reference.md#cunit-58) / [Y](reference.md#cunit-5a) and the entrance in [Order Target Unit](reference.md#cunit-5c). Reset [Main Order State](reference.md#cunit-4e) and [Main Order Timer](reference.md#cunit-54) to `0`. This order is processed when [Order Queue Timer](reference.md#cunit-85) reaches `0` and is set back to `8` afterwards, so write `0` there too to have it judged on the next frame instead of waiting for the 9-frame cycle.

```eps
function enterPortal(u, entrance) {
    if (isPortalAlive(u) == 0 || isPortalAlive(entrance) == 0) return 0;
    wwrite(u + 0x58, wread(entrance + 0x28)); // Order Target X
    wwrite(u + 0x5A, wread(entrance + 0x2A)); // Order Target Y
    dwwrite(u + 0x5C, entrance);              // Order Target Unit
    bwrite(u + 0x4E, 0);                      // Main Order State
    bwrite(u + 0x54, 0);                      // Main Order Timer
    bwrite(u + 0x85, 0);                      // Order Queue Timer: judge right away
    bwrite(u + 0x4D, 47);                     // Main Order ID: Enter (Nydus Canal)
    return 1;
}
```

### ④ Unlink — zero both sides when one dies
When an anchor that is not a Nydus Canal dies, the engine does not clear the partner anchor's link field. Left alone, it keeps an address pointing at a dead unit.
- In a trigger that runs every frame, check that both anchors are alive; if either has died, write `0` to both link fields the same way (briefly setting the type to `134`).
- When removing an anchor with the `RemoveUnit` trigger, unlink right before it.
- After unlinking, if remaining infantry try to enter again, the order is cancelled without a crash.

## Caveats
- **Group flags apply to that type for every player.** With the Zerg bit on, supply use and completed counts go to the Zerg supply pool, and the on-screen race text and SCV repair check (Terran only) also go by Zerg. Set it before creating the units so supply stays consistent. Health regeneration checks bit `0x80` of [Units.dat - Advanced Flags](reference.md#eud-664080) separately, so it does not start.
- **Never use units whose link field the engine uses for something else as anchors.** A Pylon (`156`) frees that field as its power field sprite when it dies, crashing the game. Nydus Canal (`134`), Nuclear Silo (`108`), the Hatchery line (`131`–`133`), the Ghost line (`1`, `16`, `99`, `100`, `104`) and types with the worker (`0x08`), powerup (`0x800`) or resource (`0x2000`) flags also collide on that field. Filter by type and [Units.dat - Advanced Flags](reference.md#eud-664080) before linking.
- **Do not miss the frame an anchor dies.** Run the alive check every frame, and unlink first when removing by trigger. A link left in place points at a dead unit.
- **Entrants must be non-flying ground units with the same owner as the entrance.** If there is no free ground around the exit, the entrant returns to where it was and retries on the next 9-frame cycle.
