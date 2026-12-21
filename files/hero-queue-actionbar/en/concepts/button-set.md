# Command card

> The nine buttons at the bottom right when a unit is selected. Stock buttons (move, morph, lift off, spells and so on) can be moved onto another unit's card.

```
Unit type ──▶ s_button Offset (one row per unit)
                │  button count, button array address
                ▼
             Button array (20 bytes per button)
                │  slot · icon · show condition · action · text
                ▼
             Command card on screen
```

### s_button Offset
[s_button Offset](../reference.md#eud-5187e8) (`0x5187E8`) is one 12-byte row per unit type, holding the button count, the button array address and the linked unit type ID for shared multi-selection button groups (`228` = empty group). Point the row at another array and that unit's whole card changes.

### One button
A button is 20 bytes: slot (1–9), icon, show condition, action, two values, and the text numbers for enabled and disabled. The show condition and action can only take values found in stock buttons, so only stock actions can be attached. The stock arrays are listed in [Button Set Records](../reference.md#buttons-sets-summary).

### Redraw now
A changed card shows the next time the card is drawn. To change the card of the unit selected right now, write `0xFFFF` to [Current Button Set](../reference.md#eud-68c14c) (`0x68C14C`).

## Caveats
- **Shared by all players.** Changing one unit type's card changes it for every player.
- **Some stock button arrays are shared by several units.** Spore Colony, Sunken Colony, Missile Turret and Photon Cannon share one tower array. Editing such an array changes the others too, so put new cards in unused array slots or spare tail slots.
