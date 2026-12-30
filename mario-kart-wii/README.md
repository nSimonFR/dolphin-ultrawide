# Mario Kart Wii

PAL, `RMCP01` revision 0. Works on the original game and on [Retro Rewind](https://wiki.tockdom.com/wiki/Retro_Rewind) 6.14.3.

- [`RMCP01r0.ini`](RMCP01r0.ini): ultrawide
- [`side-by-side/RMCP01r0.ini`](side-by-side/RMCP01r0.ini): ultrawide, with two players left and right instead of top and bottom

Use one of the two. They are `[OnFrame]` patches, so they work with cheats turned off.

Both also turn off the distance blur, which draws shifted soft copies of the scenery. To keep it, delete the `$No distance blur` line under `[OnFrame_Enabled]`.

## Retro Rewind

- **Offline only.** Retro WFC does not allow cheats, and I found no exception for camera codes. Its check may not notice these patches; that does not make them allowed. Remove the file before going online.
- Turn off Dolphin's cheats: the mod crashes at boot as soon as one Gecko code is on.

## Tested (Dolphin, 1920x800)

- Original game: menus, 1 player, 2 players, results
- Retro Rewind: menus, 1 player, 2 players, pause, results
- Side by side: both games, 2 players, with countdown, items, lightning, ink, names, finish and results

Not tested: 3 players, a whole 4-player race, battle, time trials, awards, credits.

The side-by-side camera, info size and blur patch came after those runs. Checked since: original game with 1 player (race start), 2 players (start, items) and 4 players (start, first turn); Retro Rewind with 2 players (start). Not rerun: finish and results.

## Known problems

- Vehicle previews on the original game's select screen are about 26 % too small.
- Retro Rewind's title picture has streaks at the sides.
- Side by side shows less to the left and right than top and bottom, but as much as one player sees in the original 16:9 game.

## How it works

`gen.py <out.ini> [--split]` builds the files (needs `keystone-engine`).

| Address | Change |
|---|---|
| `802A3EF4` | the engine's 16:9 canvas, 832 to 1088 wide: camera, culling, effects. Must be a multiple of 64, or blur leaves a band at the right |
| `80897D50`..`88` | the same for the interface |
| `8007AEB8` | full-screen pictures get wider by repeating their edge |
| `805C33C0` | race info moves to the edges, or into each player's half |
| `8059E2F4` | more memory for the vehicle previews, or vehicle select crashes |
| `80566F1C`..`44` | side by side: halve the width instead of the height |
| `80592834` | side by side: two players get the camera of 1 and 4 players with a taller view; the game's own 2-player camera is made for flat halves and looks zoomed in |
| `80258184` | distance blur off, as Retro Rewind does (code by Davidevgen) |
| `8001CDD0`..`8001D0F8`, `8001DB40`..`8001E180` | unused debugger code, holds the added routines |

## Credits

- Canvas addresses: [Wiicompiled](https://github.com/patchzyy/wiicompiled)
- Symbols: [snailspeed3/mkw](https://github.com/snailspeed3/mkw), [Retro Rewind](https://github.com/Jacherr/Retro-Rewind)
