# Dolphin ultrawide patches

Ultrawide (about 21:9) patches for GameCube and Wii games in [Dolphin](https://dolphin-emu.org): wider camera, menus and race info not stretched. Made for a 2.4:1 screen (3840x1600). 3440x1440 and 2560x1080 are within about 2 % of that shape, but untested.

| Game | Version | Extra | State |
|---|---|---|---|
| [Mario Kart Wii](mario-kart-wii) | PAL `RMCP01` rev 0, also Retro Rewind 6.14.3 | two players side by side | tested, see its page |
| [Mario Kart: Double Dash!!](mario-kart-double-dash) | PAL `GM4P01` rev 0 | | menus and races tested, split screen included |
| [Mario Party 6](mario-party-6) | PAL `GP6P01` rev 0 | needs cheats turned on | menus, boards and 11 minigames tested; some black areas and misplaced scores, see its page |
| [Mario Party 7](mario-party-7) | US `GP7E01` rev 1 | needs cheats turned on | menus, boards and 15 minigames tested, 8 players included; small flaws, see its page |
| [Mario Power Tennis](mario-power-tennis) | PAL `GOMP01` rev 0 | needs cheats turned on | matches and menus tested, see its page |
| [Super Monkey Ball 2](super-monkey-ball-2) | PAL `GM2P8P` rev 0 | | main game, all 12 party games and menus tested; Monkey Soccer scores and titles stretched |

No game files here, only patches. You need your own disc image.

## Install

1. In Dolphin, right-click the game > Properties > Info, and check the game ID and revision.
2. Copy the game's `.ini` into the `GameSettings` folder of your Dolphin user folder. If you already have a file with that name, merge the sections.
3. Set the Wii to 16:9 and play in full screen. The file sets the picture to "Stretch to Window".

To remove a patch, delete its file.

**Offline only.** These patches change the running game. Do not use them on online servers.

## Contribute

Open an issue or a pull request, with the game ID, revision, Dolphin version, screen size and a screenshot. One folder per game, with a README that says what was tested, what is still wrong and whose work it builds on. Never add game data.

This work was done with an AI coding agent (Claude Code), and checked in the running games.
