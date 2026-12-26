# Allied Dropship Shared by Two Players

## What the video shows
Red (P1) and Blue (P2) are allies. A Blue Marine is already aboard the Blue Dropship.

- A Red Marine and Firebat board the Blue Dropship, which flies to a Hydralisk next to a beacon. Only the two Red units get off; the Blue Marine stays aboard (`Red Drop 2/2`, `Blue Aboard 1`). Red's command to unload the Blue Marine is refused (`Ally Blocked 1`).
- `[K]` comparison: on the left, a Red Dropship is handed to Blue with `GiveUnits`. The Red Marine inside becomes Blue's too, so Red cannot unload it (`GiveUnits 0/1`). On the right, the troops boarded with this technique, so both Red units get off (`Handshake 2/2`).

## Concepts
```
 ① Shared boarding     ── briefly set the allied transport's owner to the passenger's and give a board order
        │                  the boarding check only looks at passenger/transport owner and free space, not existing cargo
        ▼ boarded · aborted · 35-tick limit
 ② Owner restore       ── write the original owner back at once; the mixed cargo stays aboard
        │
        ▼ when unloading
 ③ Single-passenger unload ── send a 3-byte unload command from the passenger owner's client
                              the engine checks only the passenger's owner and clears only that passenger's slot
```

### ① Shared boarding — briefly match the transport's owner to the passenger
→ Concept card: [Transport slots and subunits](concepts/transport-and-subunits.md), [Current order](concepts/current-order.md)

The boarding check of the [Move/Enter Transport](reference.md#dat-orders-92) order only looks at whether passenger and transport share the same [Player ID](reference.md#cunit-4c) and whether there is free space. It does not look at who owns the cargo already aboard. So briefly setting the transport's owner byte to the passenger's owner lets the passenger board a transport that already carries allied cargo.
- A transport is recognized by its [Unit Type](reference.md#cunit-64) having a [Units.dat - Transport Space Provided](reference.md#eud-660988) above 0. The owner is only changed if the current owner is either the original owner or the passenger's owner.
- The passenger gets the transport in [Order Target Unit](reference.md#cunit-5c), the transport's [Position X](reference.md#cunit-28) and [Position Y](reference.md#cunit-2a) in [Order Target X](reference.md#cunit-58) and [Order Target Y](reference.md#cunit-5a), and [Main Order ID](reference.md#cunit-4d) `92`.
- Setting [Main Order State](reference.md#cunit-4e) to `1` skips the first step that tells the transport to come pick the passenger up. [Order Queue Timer](reference.md#cunit-85) `0` makes the order run on the very next tick.

```eps
function orderBoardTransport(u, tr) {
    if (isInsideTransport(u, 0) != 0) return 0; // skip units already aboard
    dwwrite(u + 0x5C, tr);                  // Order Target Unit: transport
    wwrite(u + 0x58, wread(tr + 0x28));     // Order Target X
    wwrite(u + 0x5A, wread(tr + 0x2A));     // Order Target Y
    bwrite(u + 0x4E, 1);                    // Main Order State
    bwrite(u + 0x4D, ORDER_ENTER_TRANSPORT);// Main Order ID: 92
    bwrite(u + 0x85, 0);                    // Order Queue Timer
    return 1;
}
```

`GiveUnits` cannot do the same thing. Handing over a transport also moves every passenger aboard to the new owner. That is the left side of the `[K]` scene in the video.

### ② Owner restore — put it back as soon as boarding ends
While waiting for boarding, the transport's owner is set to the passenger's side again every tick. As soon as all passengers are aboard, boarding is aborted, or the 35-tick limit is reached, the original owner is written back.
- Boarding is detected by the passenger's [Status Flags](reference.md#cunit-dc) `0x40` (inside a transport) and its [Connected Unit](reference.md#cunit-80) pointing at that transport.
- After the restore, the mixed cargo stays aboard and each passenger keeps its own owner. If the transport is destroyed in this state, the cargo is cleaned up normally too.

### ③ Single-passenger unload — the unload command checks only the passenger's owner
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The unload command is 3 bytes: `[0x29, tag low, tag high]`. The engine only checks that the targeted passenger's owner is the player who sent the command; it ignores the transport's owner and the selection. When it runs, it clears only the slot holding that passenger's tag, so other players' cargo stays. A command that targets another player's passenger is dropped during processing.
- The tag is `(slot index + 1) | (generation × 2048)`, where the generation is the low 5 bits of [Uniqueness Identifier](reference.md#cunit-a5). The engine applies the command only to a live unit whose slot and generation both match.
- The command is appended to [Network Buffer](reference.md#eud-654880) with `QueueGameCommand` only on the client whose [Local Nation ID](reference.md#eud-512684) equals the passenger's owner. That client's [Network Buffer Used](reference.md#eud-654aa0) grows.
- Before appending, check that [Network Maximum Buffer Size](reference.md#eud-57f0d8) minus the used size minus 2 spare bytes leaves at least 3 bytes.
- Every client runs commands in the same order at turn boundaries, so sending from one client gives the same result everywhere. No unit fields or selection are changed.

```eps
function sendUnloadPacket(u, senderPlayer) {
    if ((dwread(LOCAL_PLAYER_ID) & 0xFF) != senderPlayer) return 0; // passenger owner's client only
    if (getQueueFreeBytes() < 3) return 0;  // max - used - 2 spare bytes
    const h = encodeUnitTag(u);             // (slot + 1) | (generation * 2048)
    bwrite(PKT_UNLOAD + 1, h & 0xFF);
    bwrite(PKT_UNLOAD + 2, (h / 256) & 0xFF);
    QueueGameCommand(PKT_UNLOAD, 3);        // [0x29, tag low, tag high]
    return 1;
}
```

## Caveats
- **Touch the send buffer only inside the local branch.** [Network Buffer](reference.md#eud-654880) and [Network Buffer Used](reference.md#eud-654aa0) are a global send buffer shared by every command. Call it only inside a branch where [Local Nation ID](reference.md#eud-512684) equals the passenger's owner, and do not change shared variables or unit fields inside that branch. Check first that at least 3 bytes are free.
- **Always restore the transport's owner.** Changing only the owner byte does not relink the unit into the per-player unit lists. Restore it right when boarding finishes, aborts or hits the 35-tick limit, or the lists get corrupted when the transport is destroyed or removed. When clearing a scene, restore it before removing units.
- **Dropships and Shuttles wait after each unit they unload.** A non-building transport gets a 15-frame wait in [Main Order Timer](reference.md#cunit-54) per unload. The unloaded unit gets a 30-frame spell cooldown and one cooldown cycle on its ground and air weapons, while a Reaver gets 30 frames in its [Main Order Timer](reference.md#cunit-54) instead. To unload in a row, send the next command after the transport's wait reaches 0.
- **Keep computer-owned transports on an idle order.** A computer transport's unload-all order ([Unload Unit (Transport)](reference.md#dat-orders-111)) drops all cargo regardless of owner. While it hovers, give it [Nothing 2 (Normal)](reference.md#dat-orders-23).
- **Extended maps above 1700 units use the 5-byte unload command (`0x62`).** The 3-byte command in this article assumes the stock 1700-unit limit.
