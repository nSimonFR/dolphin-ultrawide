# Super Monkey Ball 2

PAL, `GM2P8P` revision 0.

- [`GM2P8Pr0.ini`](GM2P8Pr0.ini): ultrawide

It is an `[OnFrame]` patch, so it works with cheats turned off. It builds on the game's own 16:9 mode and turns that on by itself, so the 4:3 setting in the options has no effect.

## Tested (Dolphin, 2.4:1)

- Menus, options, title, pause menu
- Main game: Story (stage select, one stage), Practice, Challenge, View Stage
- 1 or 2 players: all 12 party games
- 4 players: Race, Fight, Target, Boat, Dogfight

Not tested: whole games to the results screens, story films, credits, replays, 4 players in the other party games, 3 players with the final file (Race and Target worked with an earlier one).

## Known problems

- Monkey Soccer: score, team settings and big titles are stretched. The game stretches them in 16:9 too.
- The Sega logo at boot is stretched.

## How it works

`gen.py <out.ini> [aspect]` builds the file. It needs nothing but Python. Only 2.4 is tested. Each line writes only where it finds the original value, because party games are loaded over each other at the same address.

| Address | Change |
|---|---|
| `803B8734`..`40` | camera aspect, culling and screen size |
| `804EF014` | the game's 16:9 setting, on from the first frame |
| `802FDA4C` | how much sprites and text are squeezed |
| `802FD9E0`..`FDA28` | side HUD moves out, to keep its 16:9 distance to the edge |
| `8026CCB8`..`CDA4` | unused function, holds the added routines: stage select, and text the game never corrects |
| `8085CC78` and up | the same constants inside each party game |

## Credits

- The camera address comes from [gamemasterplc's 21:9 code](https://forums.dolphin-emu.org/archive/index.php?thread-43815-5.html) for the US disc
- View Stage: [SMB2WorkshopMod](https://github.com/TheBombSquad/SMB2WorkshopMod)
- Names and structures: [smb2-decomp](https://github.com/girlyoulookthebest/smb2-decomp)
