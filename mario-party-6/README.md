# Mario Party 6

Europe, `GP6P01` revision 0. These are Gecko codes: turn on Dolphin's cheats. Turn off Dolphin's own "Widescreen Hack" for this game. The file switches off the built-in "16:9 Widescreen" code by itself.

gamemasterplc published a 16:9 and a 21:9 code for this version. This file carries their numbers on to 2.4:1. The only new code gives the sides of Sink or Swim a matching colour.

## Tested (Dolphin, 1920x800 and 960x400 windows)

- From power-on with only this file: title, new save file, mode select, Party Mode.
- All six boards: overview and start. A full round on Towering Treetop: dice, walking, shop, on to the minigame. The four player panels sit as far from the edge as in 16:9 (measured on Snowflake Lake).
- 11 minigames, with computer players: What Goes Up..., Throw Me a Bone, Memory Lane (four-way split), Clean Team (two-way split), Trap Ease Artist, Odd Card Out, Pixel Perfect, Tricky Tires, Ray of Fright, Sink or Swim, Boonanza!
- Rules screens, Party, Solo and Mini-game Mode menus, Decathlon Park.

Most of this was reached through the game's own debug menu.

## Not tested

- A real 3840x1600 screen, more than one human player, the microphone games.
- A complete party, the ending, the other minigames, picking a game inside Mini-game Mode.
- A flat 2D minigame.
- The American and Japanese versions: the addresses differ.

## Known problems

- Boot logos and the title picture have black bars at the sides.
- Mode select, the stage behind the menus and Decathlon Park end before the sides of the screen: black there.
- Sink or Swim: the pond ends before the sides, plain blue there.
- E. Gadd's Garage overview, Trap Ease Artist: black corners where the scenery ends.
- Scores in minigames stay near their 4:3 place. In What Goes Up... they no longer line up with each player's column.
- Thin black lines at the top and bottom: the European picture is a little shorter.

## How it works

`gen.py <out.ini>` builds the file from `16x9.txt` and `21x9.txt`, the two original codes. Where they differ, the value continues in a straight line to 2.4:1. `802DDAA2` is the background colour.

## Credits

- 16:9 and 21:9 codes: [gamemasterplc](https://sites.google.com/site/gamemasterplcscheatcodes/nintendo-gamecube)
