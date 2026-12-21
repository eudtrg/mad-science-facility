# Unit Speech Mute That Keeps the Music Volume

## What the video shows
With one Battlecruiser and a Barracks training Marines, the same actions are compared three times.

- Stock: clicking and moving the Battlecruiser plays its voice and talking portrait, and a finished Marine plays its ready line and a minimap ping. With the stock `MuteUnitSpeech()`, voices and portrait stop but the music drops to 75% (-2.5 dB).
- Releasing only the duck and rewriting the mute flag in the same frame brings the music back to 100%, while the Battlecruiser's voice and portrait and the production ready line and ping stay blocked. An advisor alert played with `PlayWAV` comes through at full volume.
- Setting the flag back to `0` brings voices, portrait and production ping back at once.

## Concepts
```
 Stock Mute Unit Speech ──▶ mute flag = 1 ──▶ music duck (75%)
 Direct write           ──▶ mute flag = 1     (no duck call → 100%)
                                  │
       ┌──────────────────────────┼───────────────────────────┐
       ▼                          ▼                           ▼
 Select/command/production   Positional sounds            Positionless voices · PlayWAV
 return at the entrance      cut to 1/5,                  Transmission · music
 (portrait and ping skipped) distant ones skipped         → full 100%
```

### ① Direct write — skips the music duck call
The stock `Mute Unit Speech` action writes `1` to [Unit Voice Mute Flag](reference.md#eud-64086c) and then calls the music ducking function, which drops the volume to 75% (-2.5 dB). Writing `1` to the flag directly skips that duck call, so the music stays at 100%.
- Writing `0` brings speech back, and reading the value tells you this window's current mute state.
- If the stock action has already ducked the music, release the duck first with `UnMuteUnitSpeech()` and write `1` to the flag again in the same frame. Only the speech mute remains.

```eps
const SPEECH_MUTE_FLAG = 0x64086C;

// Bring music lowered by the stock action back to 100% while keeping the mute
function releaseBgmDuckKeepMute() {
    const cp = getcurpl();
    setcurpl(getuserplayerid());
    UnMuteUnitSpeech();              // stock action releases the duck
    setcurpl(cp);
    dwwrite(SPEECH_MUTE_FLAG, 1);    // back to 1 in the same frame
}
```

### ② What gets blocked and what stays
While the flag is nonzero, three paths return at their entrance: unit selection (What, Pissed, building select, fire sounds), command replies (Yes) and production complete (Ready).
- The talking portrait tied to that voice, the production-complete minimap ping and the [Last Event Position](reference.md#game-c44) update that the space bar jumps to are skipped with them.
- Positionless system and advisor voices such as not enough resources, under attack, research complete, nuclear launch detected and the chat send sound start at volume `100.0`; divided by `5.0` that is still `20.0`. The audio engine clamps at `1.0`, so they play at full volume.
- `PlayWAV`, `Transmission`, `TalkingPortrait` and background music never read this flag.
- Positional sounds such as weapon fire, explosions, deaths, abilities and worker notifications drop to 1/5 (-14 dB) after distance falloff, and distant ones whose volume falls to half or less are not played. This part is the same as the stock action.

### ③ Local flag — set per window, stays until the end
→ Concept card: [Local branches and multiplayer sync](concepts/local-vs-sync.md)

The flag is one client's audio state, so it does not feed into the synced simulation or synced random numbers. A direct write, however, skips the current-player match the stock action does, so you split by player yourself.
- During the game, `PlayWAV`, `Transmission`, menu changes and the per-frame sound tick never overwrite it. Written once, it lasts until the match ends, when the engine resets it to `0`.

```eps
function setSpeechMuteForPlayer(player, enabled) {
    if (getuserplayerid() == player) {           // only in that player's window
        dwwrite(SPEECH_MUTE_FLAG, (enabled != 0) ? 1 : 0);
    }
}
```

## Caveats
- **Wrap it in a local branch in multiplayer.** A direct write lands the same in every window, so do it inside a `getuserplayerid()` branch. The mute state you read can differ per window, so never put it in death counts or synced branch conditions.
- **Only the music duck is avoided.** The 1/5 cut on positional sounds, skipped distant sounds, and the missing talking portraits and production-complete minimap ping for select, command and production are the same as stock `Mute Unit Speech`.
- **The critter-clicking easter egg turns off too.** In single player, clicking a neutral critter 14 times in a row to blow it up is tied to the selection voice path, so it goes away as well.
- **It does not clear itself during the match.** To bring speech back, write `0` to the flag yourself.
