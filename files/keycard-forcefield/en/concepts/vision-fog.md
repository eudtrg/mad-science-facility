# Shared vision, fog and detection

> The fields that decide who sees through whose eyes. Alliances, shared vision, sight range and detection each run on their own, and the fog is repainted all at once on a fixed cycle.

```
One vision source (unit · Scanner Sweep · Map Revealer)
  radius     incomplete building 4 → blind 2 → sight upgrade 11 → otherwise Units.dat - Sight Range
  receivers  Shared Vision bits of the owner's entry | Parasite Flags
     │  several sources are OR-ed together per tile
     ▼
Tile vision ── cleared and repainted when Fog of War Update Counter hits 0 (about 100 frames)
               a moving unit repaints when it crosses a 32px tile boundary
Cloaked · burrowed unit ── that player's tile vision + Visibility Status (players that detect it, every 31 frames)

Player Alliances ── enemy or ally only · does not open vision
```

### Alliances and shared vision
[Player Alliances](../reference.md#game-e544) is a 12×12 byte matrix. Byte j of row p is how p treats j (0 enemy, 1 ally, 2 allied victory), so an alliance can run one way only. Attack targets and Foes·Allies checks read this table.
- [Shared Vision (target-index / trigger-owner bits)](../reference.md#game-fc) is a 4-byte bitmask per player. Set the receiver's bit (`1 << number`) in the entry of the player who gives vision. Each entry starts with its own bit set. An alliance does not open vision. For two players to see each other, set the other's bit in both entries.

### Vision sources and radius
[Units.dat - Sight Range](../reference.md#eud-663238) is the base radius; an incomplete building (4), blindness (2) and the sight upgrade (11) replace it rather than add to it. The usable radius is 0–11.
- Scanner Sweep and [Map Revealer](../reference.md#dat-units-101) live outside the normal unit lists, but spread vision by the same rule, following the owner's Shared Vision.
- A unit under Parasite also gives vision to the players in its [Parasite Flags](../reference.md#cunit-121) and anyone receiving shared vision from those players.

### Fog recalculation cycle
[Fog of War Update Counter](../reference.md#eud-51ce98) counts from 99 down to 0. On the round it is 0, all tile vision is cleared and repainted from the vision sources present.
- In between, lit tiles stay lit even if a source is gone or its radius shrank. A stopped unit's Sight Range change first shows on that round.
- The recalculation runs before triggers. A trigger that writes `1` makes it 0 on the next frame, which cleans up the screen and minimap fog together.
- [Fog of War Masks](../reference.md#eud-657aa0) is not linked to real vision. Fog is handled only through shared vision, vision sources and this counter.

### Cloak detection
[Visibility Status](../reference.md#cunit-e4) holds the bits of the players that detect a cloaked or burrowed unit, recalculated every 31 frames. A unit that is not cloaked always reads `0xFFFFFFFF`, so it cannot be used to judge vision.
- A cloaked unit is shown and selectable where its detection bit and that client's vision overlap.
- A player receiving shared vision sees the provider's cloaked units without a detector. A unit a detector detects is also visible to players who get vision from the detector's owner.

## Caveats
- **Shared Vision sets the receiver's bit in the giver's entry.** Swap entry and bit, and vision flows the other way.
- **Keep sight range at 11 or less.** 12 or more is ignored by the vision writer, so from the next recalculation the unit's vision and even its own sprite disappear.
- **Changed vision does not shrink at once.** When turning sharing off or removing a vision source, also write `1` to Fog of War Update Counter.
- **Turning sharing off hides the cloaked units it showed.** Without detection or Parasite, they stay visible and selected until their next detection update (up to 31 frames), then vanish.
