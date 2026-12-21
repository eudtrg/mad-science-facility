# A Protoss Building That Looks Different in Each Window

## What the video shows
P1's window is on the left and P2's on the right. Every building the Probes warp in is a real Pylon; the two Pylons on the left are an untouched control group.

- `[J]`: three Pylons warped in on the right finish as Photon Cannons in P1's window and as Pylons in P2's.
- `[K]`: the next two finish as Gateways in P1's window and Observatories in P2's, while one warped in at the lower left without the swap stays a plain Pylon in both.
- `[L]`: clearing and resetting the stage brings both windows back to the original look.

## Concepts
```
 ① Last tick before completion ── catch the frame where the warp order turns on its completion signal
        │
        ▼ during that one tick
 ② Local image write  ── each window writes a different image ID to the table by Local Nation ID
        │
        ▼ next frame
 ③ Completion         ── the engine reads the table again and builds the final graphics → each window keeps its own
        │                at the start of that frame every window restores the table
        ▼
 ④ Outside sync check ── graphics are not part of the sync check, so the game does not desync
```

### ① Last tick before completion — catches the exact frame the warp ends
→ Concept card: [Current order](concepts/current-order.md)

The Protoss building warp order [Building Is Constructed (Protoss)](reference.md#dat-orders-48) goes through build time (until [Remaining Build Time](reference.md#cunit-ac) reaches 0), warp texture (state 1) and warp flash (state 2), then sits in state 3.
- Within a frame, the engine runs order processing first and sprite updates after. So bit 0 of [Order Signal](reference.md#cunit-4f) turns on late in the frame where the warp flash ends.
- In the triggers that run afterwards, [Main Order ID](reference.md#cunit-4d) `48`, [Main Order State](reference.md#cunit-4e) `3` and signal bit 0 are all true together for exactly one frame. Also check that the unit is alive ([HP](reference.md#cunit-08) and [Sprite](reference.md#cunit-0c) are not 0).

```eps
function isWarpCompletionTick(u) {
    if (dwread(u + 0x08) == 0 || dwread(u + 0x0C) == 0) return 0; // HP, Sprite
    if (bread(u + 0x4D) != 48) return 0;  // Main Order ID: Building Is Constructed (Protoss)
    if (bread(u + 0x4E) != 3) return 0;   // Main Order State 3
    return bread(u + 0x4F) & 1;           // Order Signal bit 0
}
```

### ② Local image write — writes a different value per window for that one tick
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

Read the building sprite's [Sprite ID](reference.md#csprite-08) (Pylon `214`) and write a different image ID into that entry of [Sprites.dat - Image](reference.md#eud-666160) depending on [Local Nation ID](reference.md#eud-512684).
- For example: Photon Cannon `183` or Gateway `171` in P1's window, Pylon `189` or Observatory `161` in P2's.
- At the start of the very next frame, every window restores the same original ID (`189`). Pylons warped in later keep their normal look.

```eps
const SPRITES_IMAGE_TABLE = 0x666160; // start of the global Sprites.dat - Image table (2 bytes per sprite)

function applyLocalWarpSkin(u, spriteId, p1Img, p2Img) {
    if (isWarpCompletionTick(u) == 0) return 0;
    const me = dwread_epd(EPD(0x512684)) & 0xFF;   // global Local Nation ID: differs per window
    if (me == 0) wwrite(SPRITES_IMAGE_TABLE + spriteId * 2, p1Img);
    else wwrite(SPRITES_IMAGE_TABLE + spriteId * 2, p2Img);
    return 1;                                      // same return value in every window
}
// Start of the next frame, in every window: wwrite(SPRITES_IMAGE_TABLE + spriteId * 2, 189);
```

### ③ Completion — the engine reads the table again and sets the graphics
→ Concept card: [Images and iscript](concepts/iscript.md)

On the next frame, the state 3 completion step reads that sprite's entry in [Sprites.dat - Image](reference.md#eud-666160) again. It removes the old image, creates the building's final image, plays the Built animation (`16`) and leaves as completed (bit 0 of [Status Flags](reference.md#cunit-dc)).
- Each window built its image from the ID written in that window, so each window keeps different graphics.
- Images already created do not change when the table is restored afterwards.

### ④ Outside the sync check — graphics may differ per window
The multiplayer sync check hashes only unit type, HP, shields, energy and position, resources, the shared random seed and tile vision. [Sprites.dat - Image](reference.md#eud-666160) and the sprite and image structures are not included.
- As long as the swapped image's Init (0), Built (16) and Death (1) scripts do not use the shared random generator, both windows' random seeds stay identical bit for bit.
- DAT tables are normally shared state, but this entry is only read when graphics are created and differs only within that one tick, so it can be an exception.

## Caveats
- **The table is shared by every building of that type.** Write it only in the last tick before completion and have every player restore it at the start of the next frame, or other buildings of the same type get affected. If two or more buildings get the completion signal on the same frame, both receive the same local image, so place buildings meant to get different looks at least 10 frames apart.
- **Change nothing but the table write inside the local branch.** If shared variables, unit state or trigger flow change in only one window, the game desyncs. [Sprites.dat - Image](reference.md#eud-666160) only takes effect when both fields in its 4-byte pair are below `999`, so keep image IDs in `0`-`998`.
- **Do not use images without a Built animation.** The engine forces animation 16 right after completion, so a combat unit image that uses the full iscript but lacks 16 spawns a rock 124 pixels above the unit.
- **Random numbers in scripts or damage handling cause a desync.** An image with `waitrand` in Built, like the Assimilator (`158`), uses the shared random generator in only one window and desyncs the moment it completes. When a building loses HP, the engine also picks flame positions at random based on the main image's number of damage overlay steps, so for buildings that take damage, match the damage step counts of both windows' images or keep HP from dropping with shields or invincibility.
- **Only some images are safe to use.** Pylon (`189`), Photon Cannon (`183`), Gateway (`171`), Observatory (`161`), Robotics Facility (`192`) and Fleet Beacon (`208`) have no random numbers in Init, Built or Death and a proper Built animation.
