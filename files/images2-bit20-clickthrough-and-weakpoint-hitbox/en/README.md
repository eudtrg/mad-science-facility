# Click-Through Air Units and Weak-Point Bosses

## What the video shows
- `[J]`: right-clicking the center Battlecruiser goes through its hull and targets the Marine right below. A left-click passes through the allied Battlecruiser too, but a drag box selects it normally.
- `[K]`: three weak-point bosses. On the Battlecruiser, clicks on the air hull and the very bottom tip of the shadow pass through and only the shadow's center is caught. On the Science Vessel the outer hull passes through and only the central rotating dome is caught; on the Archon the outer electric cloud passes through and only the inner core is caught.
- `[L]`: with the shieldgate on, clicking the Battlecruiser's shadow picks the ground unit beneath it; with it off, the same spot picks the Battlecruiser's shadow again.

## Concepts
```
 ① Snapshot at creation ── for the 0 ticks a unit is created, set Images.dat - Clickable to 0 or 1 per image, then restore
        │                    that value is copied once into each image's clickable bit (0x20) and stays
        ▼
 ② Click vs drag        ── single clicks only check opaque pixels of images with the clickable bit
        │                    drag boxes ignore image bits and only read the unit's collision box
        ▼
 ③ Weak-point overlay   ── body at 0, chosen overlay at 1 → only that part is caught precisely
        │
        ▼ when two units' click candidates overlap
 ④ Live shieldgate      ── 0x100 in Units.dat - Advanced Flags turns overlay pixel checks on and off
```

### ① Snapshot at creation — keep clickability per image
→ Concept card: [Images and iscript](concepts/iscript.md)

When an image is created, the engine copies `([Images.dat - Clickable](reference.md#eud-66c150) & 1) << 5`, the `0x20` bit, into that image's [flags](reference.md#cimage-0c) once and keeps it.
- Change the value only for the 0 ticks before `CreateUnit` and restore it in the same tick, and existing units and later normally created units of the same type keep stock click behavior.
- Click-through Battlecruiser (`12`): create it with both body `218` and shadow `219` at `0`.

```eps
const IMAGES_CLICKABLE = 0x66C150; // start of the global Images.dat - Clickable table (1 byte per image)

function spawnClickThroughBc(loc, owner) {
    const orig218 = bread(IMAGES_CLICKABLE + 218);
    const orig219 = bread(IMAGES_CLICKABLE + 219);
    bwrite(IMAGES_CLICKABLE + 218, 0);         // body
    bwrite(IMAGES_CLICKABLE + 219, 0);         // shadow (1 for the shadow boss)
    CreateUnit(1, 12, loc, owner);             // each image's flags 0x20 is fixed here
    bwrite(IMAGES_CLICKABLE + 218, orig218);   // restore in the same tick
    bwrite(IMAGES_CLICKABLE + 219, orig219);
}
```

### ② Click vs drag — clicks pass through, drags still catch
- Single left and right clicks check stock GRP opaque pixels of images whose flags have `0x20`. HD (`F5` on) and SD (`F5` off) use the same stock GRP check, so the weak-point boundary is identical on both screens.
- Drag-box selection ignores image bits and reads only the unit's collision box. So even a click-through air unit is selected normally with a drag box.

### ③ Weak-point overlay — three weak-point bosses
Create with the body image at `0` and only the targeted overlay at `1`.
- **Battlecruiser shadow boss**: turn on `0x100` from ④ for the Battlecruiser type and create it with `218` `0` and `219` `1`. Clicks on the air hull (about 12 pixels above the unit center) pass through, and the ground shadow, centered 42 pixels below, is caught. The video clicks at 48 pixels, slightly below the center.
- **Science Vessel dome boss**: create it with `260` `0` and `261` `1`. The outer hull passes through, and only the upper rotating dome where the actual graphic sits (about 30 pixels above the unit center) is caught.
- **Archon core boss**: only body `134` is created at spawn; inner being `135` and swirl `136` are created together 18 ticks after the summon warp. Set `134` and `136` to `0` only for the 0 ticks of creation, and keep `135` at `1` past its creation at tick 18, restoring it at tick 22; `136` still passes through because its stock Clickable is `0`. The outer electric cloud passes through and only the inner core is caught.
- When looking for single-click candidates, unit collision boxes are only queried up to 32 pixels above the cursor. The Battlecruiser shadow, with a lower collision radius of 29 pixels, is caught only down to `+61` relative to the unit center; since the drawn shadow range varies by facing (`+9` to `+77` facing north, top `0` to `+11` and bottom `+73` to `+85` in other directions), the bottom 12 to 24 pixels drop out of the candidates.

### ④ Live shieldgate — one bit blocks and opens the weak point
→ Concept card: [Unit status and advanced flags](concepts/unit-flags.md)

A lone unit is checked directly against the combined box of its `0x20` images. Only when two units' click candidates overlap does the engine check `0x100` (`HasClickableOverlays`) in [Units.dat - Advanced Flags](reference.md#eud-664080) to decide whether overlay pixels are checked too. With `0`, only the main image is checked.
- Place a ground escort beneath the Battlecruiser shadow (48 pixels below), clear of the hull (which reaches 36 pixels below).
- Clearing `0x100` for the Battlecruiser type mid-game drops the shadow overlay from the candidates, so a click on the same pixel goes to the ground escort (shieldgate blocking). Setting it again makes the Battlecruiser weak point catch immediately.
- Save the original bit and restore it when the scene ends.

```eps
// Flip only 0x100 in the global Units.dat - Advanced Flags table (4 bytes per type)
function setUnitOverlayFlag(uid, enable) {
    const addr = 0x664080 + uid * 4;
    const cur = dwread(addr);
    if (enable != 0) dwwrite(addr, cur | 0x100);  // check overlay pixels too (weak point open)
    else dwwrite(addr, cur & 0xFFFFFEFF);         // main image only (shieldgate blocking)
}
```

## Caveats
- **Restore Clickable in the same tick, right after creation.** It is a global table shared by every player and every unit type using that image, so same-type units created while it is open change too. Run it identically in every player's triggers in the same frame.
- **`0x100` applies to the whole type at once.** Advanced Flags is reflected live on every unit of that type, so use a dedicated boss unit type that does not mix with normal units, and restore the original bit when the scene changes or ends.
- **Always keep the Archon swirl (`136`) at `0`.** When creating the Archon core boss, requests to open `136` at `1` are refused.
- **The bottom 12 to 24 pixels of the Battlecruiser shadow are never caught.** The shadow's extent varies by facing, but it is only caught down to `+61` from the unit center, so when guiding players to or staging the shadow weak point, aim around the shadow's middle (42 pixels below) and down to `+61`.
