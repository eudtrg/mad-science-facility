# A Corsair That Plays Any Sound Effect

## What the video shows
One Corsair moves between three pads on the left, center and right of the screen and plays a sound on each. The text at the top shows the chosen sound effect, the pan direction and the ping guard state.

- First half, ping guard off: the Yamato Gun, a nuclear alert, a Kerrigan voice line and the Zealot ready line play in turn from the left, center and right. Each time a green ping appears on the minimap and the console portrait switches to the Corsair.
- Second half, ping guard turned on with `[L]`: while a scanner sweep, an Ultralisk roar, a large explosion and the Battlecruiser ready line play, the console shows Sarah Kerrigan's talking portrait and no minimap ping appears.

## Concepts
```
 ① Sound ID swap    ── write the sound ID (1–1645) into the Corsair's "Ready" sound slot
        │
 ② Order arm        ── in the same frame, set the Archon-merge completion order at its completion step
        │
        ▼ next engine tick
    Completion path ── plays the ready sound and returns to idle in the same tick
        │
        ▼ start of the next frame
    Restore the original ID

 ③ Ping hiding      ── while a talking portrait is up, the minimap ping bundle is skipped
 ④ Per-window sound ── only the 2-byte sound ID differs per window
```

### ① Sound ID swap — borrows the ready sound slot for one tick
[Units.dat - "Ready" Sound](reference.md#eud-661fc0) is a 2-byte ready sound ID per unit type. In the frame the sound should play, write the chosen ID into the slot of the emitter type (the demo uses the Corsair, `60`, original value `1041`), then restore it at the start of the next frame.
- The Remastered sound effect table has 1,646 entries, `0..1645`. Entries `0..1143` are the 1,144 stock sounds, `1144` is the rank-up alert, and `1145..1645` are announcer voices. None of the three playback paths checks the upper bound, so `1646` or above reads past the table and crashes; `0` plays nothing and leaves only the ping and portrait.
- Ready sound playback reads this slot only when the emitter's owner is this window's player and [Unit Voice Mute Flag](reference.md#eud-64086c) is `0`. This path sets a 100% volume floor, so it is not cut by distance falloff like ordinary sound effects. If the unit is yours and in vision, it plays at full volume even more than two screens from the camera.
- Left/right pan comes from the unit's X relative to the camera's X, clamped to `-1..+1`. Put the Corsair on the left, center or right of the screen and the sound comes from that side.

### ② Order arm — jumps straight into the Archon-merge completion path
→ Concept card: [Current order](concepts/current-order.md)

Order 106 ([Completing Archon Summon](reference.md#dat-orders-106)) runs every frame regardless of the order timer. If [Main Order State](reference.md#cunit-4e) is `1` and bit 2 (`0x04`) of [Order Signal](reference.md#cunit-4f) is set, it skips the merge wait and goes to the completion path.
- The completion path calls pathing cleanup, a selection UI refresh and ready sound playback in turn. It then queues one order from that type's [Units.dat - Human Init Action](reference.md#eud-662268) and pops and starts it in the same tick.
- So [Order Queue Count](reference.md#cunit-84) and order pool usage stay the same. No animation is called, so no "rock" (a stray boulder above the unit) appears, and the unit's type, HP and position are untouched.

```eps
function armOrder106(u) {
    bwrite(u + 0x4E, 1);                     // Main Order State: completion step
    bwrite(u + 0x4F, bread(u + 0x4F) | 4);   // Order Signal bit 2
    bwrite(u + 0x4D, ORDER_COMPLETE_ARCHON); // Main Order ID: 106
}

function triggerSfx(u, sfxId) {
    if (isValidEmitter(u) == 0) return 0;
    if (isValidSfxId(sfxId) == 0) return 0;
    if (bread(u + 0x4D) == ORDER_COMPLETE_ARCHON) return 0;
    wwrite(READY_SOUND_TABLE + wread(u + 0x64) * 2, sfxId);
    armOrder106(u);
    return 1;
}
```
At the start of the next frame, `finishBracketIfIdle(u, uid, originalId)` checks that order 106 has finished and restores the slot.

### ③ Ping hiding — a talking portrait blocks the ping bundle
After playing the ready sound, the engine calls one bundle — portrait refresh, recording the last event position the spacebar jumps to, unit highlight and minimap ping — whether or not the sound actually played. While a talking portrait is up, the whole bundle is skipped.
- `TalkingPortrait` only turns on this window's portrait state and sets an expiry timer; it does not block sound. That makes it a switch that keeps the sound and removes the ping.
- While hiding pings, call `TalkingPortrait(16, 2000)` again every 6 frames. To end it, call the same action with `1` ms to overwrite the timer; it clears on the next frame.

### ④ Per-window sound — only the sound ID is written locally
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The sync check does not hash [Units.dat - "Ready" Sound](reference.md#eud-661fc0), audio channels or portrait state, and the playback path does not use the shared random number. Arm and restore the order identically in every window and write only the 2-byte sound ID picked with [Local Nation ID](reference.md#eud-512684) differently per window: P1 and P2 can hear different sounds in the same tick without a desync.

```eps
const me = dwread_epd(EPD(LOCAL_PLAYER_ID)) & 0xFF;
if (me == 0) wwrite(READY_SOUND_TABLE + uid * 2, sfxP1);
else         wwrite(READY_SOUND_TABLE + uid * 2, sfxP2);
armOrder106(uP1);                  // arm identically in every window
if (hasP2 == 1) armOrder106(uP2);
```

### First-use sounds
A sound effect not yet in memory is read from disk when playback is requested. The engine timestamps right before the read and drops the playback if 80 ms have not passed right after it, so on a fast disk the first call silently just loads the sound. The demo fires a first-use preset once more 4 frames later, except the large explosion preset, which is loaded by default. Sounds that play one at a time, such as voices and the Yamato Gun, have overlaps filtered by the engine.

## Caveats
- **The ready sound slot is shared by all players.** If a unit of the same type finishes training or another Archon merge completes during the swapped tick, that unit also plays the swapped sound. Use an emitter type your map does not actually use, and always restore the original value at the start of the next frame.
- **Filter sound IDs and emitter units.** Use only IDs `1..1645`. Ready sound slots exist only for types `0..105`, and the engine skips sound for the Interceptor (`73`) and Scarab (`85`). Also exclude types with a turret ([Units.dat - Subunit 1](reference.md#eud-6607c0) not `228`, such as the Goliath and Siege Tank) and turret objects ([Sub Unit](reference.md#cunit-70) not 0). Use a dedicated unit with an empty order queue so the queue count stays `0`, and make it invincible with bit `0x04000000` of [Status Flags](reference.md#cunit-dc).
- **The first call of a first-use sound may be silent.** Fire it again at least 3 frames later, or fire it once right after the map starts. Sounds already loaded can be fired every 2 frames.
- **Do not combine with `MuteUnitSpeech`.** Speech mute blocks ready sound playback itself. `Transmission` shows its own minimap ping and pauses trigger progress, so it does not work for ping hiding. `TalkingPortrait` changes no game state other than switching the console portrait to the given unit's face.
- **Inside the local branch, only write the sound ID.** Arming the order, counting and restoring run with the same values in every window. The sound plays only in the emitter owner's window, so give each player one emitter of their own and arm them together in the same frame.
