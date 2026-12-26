# Custom-Graphic Doors That Stay in Sync Through Fog

## What the video shows
Two windows side by side: P1 on the left toggles fog on and off, while P2 on the right always has vision. The two players do not share vision.

- In the middle stand three doors shaped like a Marine, Zealot and Hydralisk, and a Supply Depot shaped like a Pylon.
- `[J]` When P1 goes into fog, P1's screen keeps the custom-graphic ghosts of the three doors, and the Supply Depot hides with no ghost. Going in and out of fog many times, both windows keep running together without desyncing.
- `[K]` Switching the doors to Battlecruiser, Marine and Zealot shapes and the Supply Depot to a Photon Cannon shape, then going in and out again, gives the same result.

## Concepts
```
 When a building or door leaves the local player's vision (in that window only)
   a temporary fog-ghost image is built from the "current value" of Sprites.dat - Image, and Init runs from tick 0
        │
        └─ ① if that image's Init has waitrand → only that window consumes more shared random → desync

 ② Doors (205–208)  custom image only at creation → switch back to 742 in the same pass
                     body and ghost keep the custom graphic · only temp Init runs 742 → 0 random calls

 ③ Normal buildings  turn off Status Flags 0x02 (grounded building) after creation → ghost creation is skipped
                     turn 0x02 back on right before removal → tile occupancy is released normally
```

### ① Why it desyncs — fog ghosts are created only in that window
→ Concept card: [Shared vision, fog and detection](concepts/vision-fog.md)

When a building or door (203–213) leaves the local player's vision, the engine creates a temporary fog-ghost sprite only on that player's client.
- First, it builds a temporary image from the image number currently written in [Sprites.dat - Image](reference.md#eud-666160), a global table with 2 bytes per sprite, and runs its `Init` animation from tick 0; then it deletes that image right away and copies the images on the living body, including their IDs and frames, as the ghost.
- If the custom image used to create the door is still in that table, and that image's `Init` has a random wait `waitrand` on its first tick (for example the Marine, `239`), only the window that went into fog consumes extra shared random ([Last Random Number](reference.md#eud-51ca14)). Other windows with vision create no ghost, so the random numbers split at once and the game desyncs. A single entry into fog is enough to advance the random number several extra times.

### ② Doors — custom image only at the moment of creation
→ Concept card: [Images and iscript](concepts/iscript.md)

- Doors (205–208) have the creation bit off in stock [Units.dat - Staredit Availability Flags](reference.md#eud-661518), so set it to `0x1CF` (including bit `0x2`) before the first creation.
- Right before creating, write the desired image number into the door's own sprite slot in [Sprites.dat - Image](reference.md#eud-666160), call `CreateUnit`, then switch it back to `742` **inside the same trigger pass**. Each door has a different slot: door 205 in the demo is slot 381, and 206 is slot 382.
- The iscript of image `742` ([Left Upper Level Door](reference.md#dat-images-742)) is just `playfram 0 → wait 125`, with no random calls, child sprites or overlays. The door body already created keeps the custom image it was created with, and no matter who goes into fog afterwards, only the temporary `Init` from the step above runs on `742` and uses no shared random, and the ghost left behind keeps the body's custom look.
- The table packs two 2-byte slots into each aligned 4 bytes, and when it is applied it checks that both values are below `999`. So before writing, check that both the target slot and its neighbor (`sprId ^ 1`) are below `999`.

```eps
function setSpriteImageSafe(sprId, imgId) {
    if (sprId >= 517 || imgId >= 999) return 0;
    const neighborSpr = sprId ^ 1;                    // neighbor slot in the same 4 bytes
    if (neighborSpr < 517 && wread(0x666160 + neighborSpr * 2) >= 999) return 0;
    wwrite(0x666160 + sprId * 2, imgId);              // Sprites.dat - Image
    return 1;
}

// Door creation: create with the custom image, switch back to 742 in the same pass
setSpriteImageSafe(sprId, customImg);
CreateUnit(1, uidDoor, loc, owner);
setSpriteImageSafe(sprId, 742);
```

### ③ Normal buildings — never create a ghost
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

Normal buildings that are not doors (for example the Supply Depot, `109`) only create a fog ghost while the grounded-building bit (`0x02`) in [Status Flags](reference.md#cunit-dc) is on.
- So right after creating it with a custom image, restore the table to the original image number and turn that building's `0x02` off; the call that creates the temporary sprite is skipped when entering fog. The demo code also sets the invincible bit (`0x04000000`) at the same time.
- Calling `RemoveUnit` with `0x02` off leaves the tile occupancy behind and blocks rebuilding on that spot. Always turn `0x02` back on right before removal.

```eps
// Right after creation: grounded-building bit off, invincible on
dwwrite(u + 0xDC, (dwread(u + 0xDC) & 0xFFFFFFFD) | 0x04000000);

// Right before RemoveUnit: turn the grounded-building bit back on
function prepareBuildingRemove(u) {
    if (u == 0 || bread(u + 0x4D) == 0 || dwread(u + 0x0C) == 0) return 0;
    dwwrite(u + 0xDC, dwread(u + 0xDC) | 0x02);
    return 1;
}
```

## Caveats
- **Always switch the door image back in the same pass.** If it is put off until the next frame after `CreateUnit`, anyone entering fog during that one tick splits the random numbers.
- **Check the neighbor slot when writing the table.** If the neighbor slot in [Sprites.dat - Image](reference.md#eud-666160) holds `999` or more, the whole copy can fail when it is applied. Always write through the guard function above.
- **Doors cannot have their ghosts turned off.** For doors (203–213) the condition for creating fog ghosts is built into the engine, so the grounded-building bit does not stop it. For doors, always use the switch-back-to-`742` method.
- **Pick building images with `anim 16 (Built)` for custom graphics on normal buildings.** Normal buildings call this animation when they complete, so use images that declare it, such as the Pylon (`189`), Photon Cannon (`183`) or Armory (`268`); otherwise the sprite freezes like a rock or the body turns invisible. If you must use a non-building image, set [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) to `0` only on the creation tick and restore it afterwards.
- **Normal buildings with ghosts turned off hide at once in fog.** No ghost remaining in fog is the result of this method. Always turn the grounded-building bit back on before removal so the tile occupancy is released.
