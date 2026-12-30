# Mario Party 7

US, `GP7E01` revision 1. These are Gecko codes: turn on Dolphin's cheats. Turn off Dolphin's own "Widescreen Hack" for this game. The file switches off the built-in "16:9 Widescreen" code by itself.

It is an ultrawide version of gamemasterplc's 16:9 code. That code widens the camera and keeps text and menus unstretched. New here:

- the 2.4:1 numbers
- scores, corner timers and the players' panels on the boards sit at the screen edges
- the background of the rules and results screens fills the picture
- things at the sides of the boards are no longer skipped when drawing
- where a board's sky or a menu's room ends, a matching colour replaces black

## Tested (Dolphin, 1920x800 and 960x400 windows)

- From power-on with only this file: title, new save file, main hall.
- All six boards: overview and start. A full round on Grand Canal: dice, walking, shop, Bowser. The four player panels sit as far from the edge as in 16:9.
- 15 minigames, all with computer players: Fun Run, Ghost in the Hall (four-way split), Easy Pickings, Sphere Factor (two-way split), Pokey Pummel, Pyramid Scheme, Kart Wheeled, Warp Pipe Dreams, Balloonatic, Deck Hands, Take Me Ohm, Stump Change, Cointagious, Stick and Spin (flat puzzle, fills the width), and Real Smoothie with 8 players.
- Rules screens, 4-player and duel results, Party, Solo, Deluxe and Minigame Cruise, Duty-Free Shop, Control Room, both free play menus.

Most of this was reached through the game's own debug menu.

## Not tested

- A real 3840x1600 screen, more than one human player, the microphone games.
- A complete party, the ending, most of the other minigames, the other 8-player games.
- Any other version of the game, or another screen shape (`gen.py` takes the width as second argument).

## Known problems

- Boot logos have black bars at the sides.
- File select: the file list outside the old picture shows at the left, with black gaps.
- Where a sky or room ends, the fill colour is flat, so its edge is visible: board overviews, Solo and Deluxe Cruise, free play menus.
- Balloonatic, Pyramid Scheme, Deck Hands, Stump Change: small black areas at the sides or corners, mostly in the intro.
- Message boxes in menus and the bars on the results screen end square at the right.
- Scores in the bottom row of a minigame stay where the 4:3 picture had them.

## How it works

`gen.py <out.ini>` builds the file from `16x9.txt`, the original 16:9 code (needs `keystone-engine`).

| Address | Change |
|---|---|
| from the 16:9 code | camera, sprite canvas (576 to 1036.8 wide), windows, rules screen, boards |
| `80027364` | rules and results screens: width of the three background models |
| `80073A2C`, `80073A64`, `80073AD4` | timers in the top row move to the edge |
| `80049060`, `80075108` | score boxes and numbers in the top row move to the edge |
| `800107DC` | icons that minigames put beside those scores move too |
| `801937C8`, `80194320`, `801949C0` | players' panels on the boards, pinned to the edges instead of spread |
| `80152BA8` | boards: background colour per board |
| `802F2EAA` | menus: background colour per menu |
| `80158C88` | boards: wider visibility check |

Rules screens and minigames share memory, so some codes first check which module is loaded.

## Credits

- 16:9 code: [gamemasterplc](https://sites.google.com/site/gamemasterplcscheatcodes/nintendo-gamecube), also shipped with [Dolphin](https://github.com/dolphin-emu/dolphin/blob/master/Data/Sys/GameSettings/GP7E01.ini)
- Function names: [mariopartyrd/marioparty7](https://github.com/mariopartyrd/marioparty7)
