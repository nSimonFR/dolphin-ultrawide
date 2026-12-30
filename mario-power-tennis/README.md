# Mario Power Tennis

PAL GameCube version, `GOMP01` revision 0. Gecko codes: turn on Dolphin's cheats.

`GOMP01r0.ini` draws the game in 2.4:1. `gen.py` makes that file (needs LLVM's `llvm-mc` and `llvm-objcopy`).

## What it does

- Match camera at 2.4:1: more court at the sides, nothing stretched
- Menus, texts and HUD keep their shape
- Score boxes of both teams and the statistics box sit at the screen edges, also when they change sides with the server
- Menu backgrounds fill the screen with mirrored copies of the picture; title bars, fades, the Versus and pause screens use the full width

## Tested

Off-screen in Dolphin at 1920x800, from save states, in several steps while the code was being finished:

- main menu, character, court and mode selection, setup screen, control options, tournament screens, pause menu
- a complete singles match against the computer: serves, scores, statistics, change of court, replay, match point, win scene
- the start of a doubles match with four players, serving from both sides
- Peach Dome (hard and grass) and Gooper Blooper Court
- title screen and the demo match that follows it (a jungle court), with power shot scenes of Bowser and Peach
- one special game, Artist on the Court

The final file was also started from scratch: in 60 Hz mode at 1920x800 up to the first serve of a match, and at 3840x1600 up to the health warning.

## Not tested

- power shot scenes of the other characters
- intro movie
- the other courts and special games, ring matches, item battle, trophy ceremony
- doubles with one to three people, and a doubles match to its end

## Known problems

- When the camera flies in low (start of a match, change of court), there are black gaps beside the near stands for about a second: the stadium has no scenery there. In Peach Dome the bottom corners can also be black for a moment.
- "Replay", the big score between points and the readouts of the special game stay at their 4:3 distance from the middle.
- The title screen has black sides.
- Mirrored lettering shows in some menu backgrounds.
- The 50/60 Hz question, the health warning and the opening logos are still stretched.

## Credit

- Ralf: the PAL 16:9 code (`04289E9C`) on the [Dolphin wiki](https://wiki.dolphin-emu.org/index.php?title=Mario_Power_Tennis_%28GC%29). It gave the address of the match camera's shape. takla posted [21:9 values](https://forums.dolphin-emu.org/archive/index.php?thread-41261-1.html) for it. These codes stretch the HUD and the menus.
- gamemasterplc: the [US 21:9 code](https://gamemasterplc-archive.naylahanegan.com/gamecube/mario-power-tennis-gome01/).
- dew0001: [toadstool-tour-mod](https://github.com/dew0001/toadstool-tour-mod), for the idea of placing HUD parts by the function that draws them.
