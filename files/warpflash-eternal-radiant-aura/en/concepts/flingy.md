# flingy

> The number that bundles how a unit looks and how it moves. A unit type points at one flingy, and the flingy sets the look (sprite) and the movement values.

```
Units.dat - Graphics (Flingy ID) ──▶ one Flingy.dat entry
                                       ├─ Sprite          look
                                       └─ movement        Top Speed · Acceleration · Halt Distance
                                                          Turn Radius · Movement Control
        │
        ▼ when a unit is created
  copied into that unit's fields: Flingy ID · Movement Type · Top Speed · Acceleration · Turn Radius
```

### Units.dat - Graphics (Flingy ID)
[Units.dat - Graphics (Flingy ID)](../reference.md#eud-6644f8) is the flingy number (0–208) a unit type uses. Give it another flingy and units of that type are born with another unit's look and movement.

### Flingy.dat
A flingy entry holds [Flingy.dat - Sprite](../reference.md#eud-6ca318) and the movement values: [Flingy.dat - Top Speed](../reference.md#eud-6c9ef8), [Flingy.dat - Acceleration](../reference.md#eud-6c9c78), [Flingy.dat - Halt Distance](../reference.md#eud-6c9930), [Flingy.dat - Turn Radius](../reference.md#eud-6c9e20), [Flingy.dat - Movement Control](../reference.md#eud-6c9858).
- These values are read when a unit is created and stored in its fields. Only Halt Distance is not copied and is read straight from the table while moving (when speed and acceleration match the table). Top Speed, Acceleration and Turn Radius are recalculated from the table and overwrite the unit's fields on Stim Pack, Ensnare, movement upgrade completion or owner change.

### One unit's fields
The values copied at creation are that one unit's fields: [Flingy ID](../reference.md#cunit-24), [Flingy Movement Type](../reference.md#cunit-27), [Flingy Top Speed](../reference.md#cunit-34), [Flingy Acceleration](../reference.md#cunit-48). Writing them changes only that unit and leaves others of the same type alone.

### Movement type
[Flingy Movement Type](../reference.md#cunit-27) decides what computes the movement.
- Flingy movement: speed rises or falls by Acceleration ÷ 256 pixels each frame, up to Top Speed ÷ 256 pixels per frame.
- Animation movement (`2`, walking units): the walk animation's `move` commands set the distance. Changing Top Speed or Acceleration then does not change movement.

## Caveats
- **Do not give units a weapon projectile flingy (141–171, 201–206).** The turn value wraps from 255 to 0, and deceleration can divide by zero and crash the game.
- **To change just one existing unit, write its fields directly.** Stim Pack, Ensnare, movement upgrade completion or an owner change overwrites them with the Flingy.dat values at that time, so write them again.
- **Things that move by animation, like Scarabs, ignore both the table and the fields.**
- **Keep speed at or below 46341 (about 181 pixels per frame).** Above that, the stopping distance math overflows and forces a slowdown.
