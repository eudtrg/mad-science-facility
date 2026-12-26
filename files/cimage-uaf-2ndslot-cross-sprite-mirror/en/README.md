# Mirror Units Tracking Another Unit or Missile

## What the video shows
- `[J]`: while the red Mutalisk on the left circles and attacks an Overlord, the full-color blue Mutalisk on the hologram pad to the right copies its 32-direction turning and 5-frame wing flap.
- `[K]`: while a slow homing missile fired by a Scout chases a circling target along a curve, the blue Wraith on the right points along the missile's heading in 32 directions like a compass.
- `[L]`: clicking the red Mutalisk to move, turn and attack makes the mirror unit on the right follow in real time.

## Concepts
```
 Frame T   ① Hang the anchor   ── for the 0 ticks the mirror unit is created, its main image becomes a trap image
                                  the trap hangs the next-numbered full-color body as a 'follow main graphic' anchor
           ② Hold it in place  ── in the same 0 ticks, its init orders are set to 'do nothing'
              │
              ▼ about 48 ticks later (frame D) only the trap image dies
           ③ Free and hijack   ── the anchor keeps the unit alive; the main graphic pointer still points at the freed slot
              │                   at D+3 the source unit's or missile's image takes that slot (2nd in the free list)
              ▼
           ④ Follow drawing    ── every frame the anchor draws that image's direction and frame
```

### ① Hang the anchor — a 0-tick bracket around creating the mirror unit
→ Concept card: [Images and iscript](concepts/iscript.md)

Right before the `CreateUnit` that makes the mirror unit (a Mutalisk or Wraith), change the values below, and restore them right after in the same trigger. Get the created unit by reading [First Empty Unit](reference.md#eud-628438) before creation.
- Set the mirror unit sprite's [Sprites.dat - Image](reference.md#eud-666160) to trap image `37` (Mutalisk) or `242` (Wraith).
- Set the trap image's [Images.dat - Iscript ID](reference.md#eud-66ec48) to `151` and its [Images.dat - Drawing Function](reference.md#eud-669e28) to `17` (warp flash timer).
- Set the body image numbered right after the trap (`38` Mutalisk, `243` Wraith) to Iscript ID `275` (`followmaingraphic`) and [Images.dat - Use Full Iscript](reference.md#eud-66d4d8) `0`.
- Change the Iscript ID of spark image `214` to `250` (`wait 2` then `end`). Only this field stays changed until frame D.

```eps
// Frame T, blue Mutalisk (43) mirror: change the global Sprites/Images.dat tables for 0 ticks
function spawnMutaAnchor(loc) {
    wwrite(0x666160 + 151 * 2, 37);   // sprite 151's Image: trap 37
    dwwrite(0x66EC48 + 37 * 4, 151);  // trap Iscript ID: imgulnextid 0, 42
    bwrite(0x669E28 + 37, 17);        // trap Drawing Function: warp flash timer
    dwwrite(0x66EC48 + 38 * 4, 275);  // anchor (37+1) Iscript ID: followmaingraphic
    bwrite(0x66D4D8 + 38, 0);         // anchor Use Full Iscript
    dwwrite(0x66EC48 + 214 * 4, 250); // spark: wait 2 then end (kept until frame D)
    CreateUnit(1, 43, loc, P2);
    // right after, in the same trigger, restore every field except 214
}
```

Script `151`'s Init is `imgulnextid 0, 42`, so it creates the image numbered right after itself (`37+1=38`, `242+1=243`) 42 pixels below. Since that image is set to follow the main graphic during those 0 ticks, a full-color, team-colored, 32-direction anchor hangs on.
- Why not the shadow numbers (`39`, `244`): `39` and `244` share the body GRP in SD, but in HD they use dedicated shadow textures whose pixels are all black. To be full color in both HD and SD, the body image number must be attached as the overlay.

### ② Hold it in place — so the mirror unit does not act on its own
→ Concept card: [Current order](concepts/current-order.md)

Inside the same bracket, set the mirror unit type's [Units.dat - Computer Init Action](reference.md#eud-662ea0), [Units.dat - Human Init Action](reference.md#eud-662268) and [Units.dat - Idle Order](reference.md#eud-664898) to `23` ([Nothing 2 (Normal)](reference.md#dat-orders-23)), and restore them to `2` right after creation. The mirror unit spawns with an order that does nothing and returns to that order when idle, so it stays put.

### ③ Free and hijack — put the source image into that slot at D+3
→ Concept card: [Unit linked lists and free pool](concepts/unit-lists.md)

With Drawing Function `17`, the trap image's timer runs out about 48 ticks later; it enters Death alone and sets bit `0` of the mirror unit's [Order Signal](reference.md#cunit-4f). The frame this signal appears is D.
- At frame D, restore `214`'s Iscript ID to its stock `143`.
- Script `151`'s Death spawns spark `214` and frees only itself after `wait 3` and `end`. With `214` at `250`, the spark is freed first at D+2, and at D+3 the trap image lands in exactly the 2nd slot of the image free list (right behind the head).
- The mirror unit sprite's main graphic pointer is not cleared and keeps pointing at the freed slot. The full-color anchor keeps the sprite alive.
- Acts 1 and 3 (Mutalisk): at D+3 create one map revealer (a one-image dummy) to use up the 1st slot, then create the red source Mutalisk right after. The source's main image takes the 2nd slot.
- Act 2 (homing missile): with no dummy, fire the Scout air weapon that launches two missiles at once. The first missile image takes the 1st slot and the second takes the 2nd.

```eps
// Frame D: the frame bit 0 of the mirror unit's Order Signal turns on
function onFrameD(mirror) {
    if ((bread(mirror + 0x4F) & 1) == 0) return 0;
    dwwrite(0x66EC48 + 214 * 4, 143); // spark Iscript ID back to stock
    return 1;
}

// Frame D+3: the dummy takes free-list slot 1, the source takes slot 2 (the freed trap)
function onFrameD3(offstage, loc) {
    CreateUnit(1, 101, offstage, P2); // map revealer (one image)
    CreateUnit(1, 43, loc, P1);       // red source Mutalisk
}
```

### ④ Follow drawing — no trigger work once linked
The image that takes the 2nd slot is now the mirror unit's main graphic. The anchor draws the main graphic's frame and direction every frame, so the source unit's 32-direction turning and wing flaps are copied at 60fps in both HD and SD. Even the heading of a homing missile, which triggers cannot read directly, shows up as is.

### Slowing the Act 2 homing missile
→ Concept card: [Flingy](concepts/flingy.md)

To make the curved chase visible, set [Weapons.dat - Remove After](reference.md#eud-657040) of Scout air weapon `74` to `255` (stock `30`), and for air missile flingy `154` set [Flingy.dat - Top Speed](reference.md#eud-6c9ef8) to `1400` (stock `8533`) and [Flingy.dat - Turn Radius](reference.md#eud-6c9e20) to `10` (stock `13`, keep it `1` or more). Restore them all when the scene changes.

## Caveats
- **Every table used is shared by the whole map.** The Sprites.dat, Images.dat and Units.dat fields apply to all players and every unit or image of that type, and the three missile fields to the whole weapon. Restore the mirror unit bracket's 8 fields within the same tick, spark `214` at frame D, and the three missile fields when the scene changes. It is an ordered synced sequence, so run it identically in every player's triggers in the same frame.
- **The anchor must match the hijacking image in 32-direction turning and frame layout, and have enough frames.** The anchor takes the source's base frame, direction slot and flip and draws that frame number from its own GRP, so the total frame counts do not have to match as long as the anchor's frame count is greater than that number. The pairs used here are Mutalisk 85 frames to 85 frames and Wraith 17 frames to the air missile's 17 frames.
- **Use only non-building, subunit-free units with normal movement as the mirror unit.**
- **No other image may be created or freed around D+3.** If another effect, bullet or unit allocates or frees an image between the trap being freed and the trigger's creation, the 2nd slot order shifts. Place stage decorations and vision units before frame T.
- **When cleaning up, remove the mirror unit before the source.** The mirror unit's main graphic points at the source's image.
