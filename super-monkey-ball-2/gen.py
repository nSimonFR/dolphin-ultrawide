#!/usr/bin/env python3
"""gen.py <out.ini> [aspect]: ultrawide patch for Super Monkey Ball 2, EU disc GM2P8P rev 0, on top of its own 16:9 option.

Every line is "address:dword:new:old": Dolphin writes only where it finds the old value, so a minigame's
lines do nothing while another module sits at the same address.
"""
import struct, sys

A = float(sys.argv[2]) if len(sys.argv) > 2 else 2.4
K = A / (16 / 9)          # how much wider than 16:9
S = (4 / 3) / A           # sprite squeeze: 0.75 at 16:9
f = lambda v: struct.unpack(">I", struct.pack(">f", v))[0]
d = lambda v: struct.unpack(">II", struct.pack(">d", v))

# module: load address of the file, offsets of .text, .rodata, .data
ML = 0x802462A0           # main_loop, always loaded
SUB = 0x8085CBA0          # every other module
SUB2 = 0x80850D40         # except tennis
SEC = {"main_loop": (ML, 0xD8, 0x171E60, 0x180060), "sel_ngc": (SUB, 0xD8, 0x2C250, 0x2D4B8), "main_game": (SUB, 0xD8, 0x22430, 0x22FF0),
       "boat": (SUB, 0xD8, 0x26740, 0x279E8), "dogfight": (SUB, 0xD8, 0x17F48, 0x18B68), "mini_fight2": (SUB, 0xD0, 0x2FA40, 0x305D0),
       "pilot2": (SUB, 0xD8, 0x146E0, 0x15080), "rel_mini_billiards": (SUB, 0xD0, 0x329C0, 0x37728), "tennis": (SUB2, 0xD0, 0x27B98, 0x28D20),
       "rel_mini_futsal": (SUB, 0xD0, 0x2CC00, 0x2DFB8)}
T, R, D = 1, 2, 3
at = lambda m, sec, off: SEC[m][0] + SEC[m][sec] + off
out = []
def word(m, sec, off, new, old): out.append((at(m, sec, off), new, old))
def flt(m, sec, off, new, old): word(m, sec, off, f(new), old if isinstance(old, int) else f(old))   # old: float, or its bits
def dbl(m, sec, off, new, old):
    for i in range(2): word(m, sec, off + 4 * i, d(new)[i], d(old)[i])
def spare(m, text, base, spot, new, old):
    """lfs f1,x(reg) at text reads a constant others share: point it at a new float in an unused error message."""
    ins, reg_rodata = base
    word(m, D, spot, f(new), old)
    word(m, T, text, (ins & 0xFFFF0000) | (at(m, D, spot) - at(m, R, reg_rodata) & 0xFFFF), ins)

# --- the game's own 16:9 option, on from the first frame: the save sets it only after the logos and the title
WIDE = "0x804EF014:byte:0x01:0x00\n"
# --- camera: projection, culling, virtual screen size
flt("main_loop", R, 0x644, A, 16 / 9)
flt("main_loop", R, 0x640, 853.333313 * K, 0x44555555)
flt("main_loop", R, 0x648, 739.00836 * K, 0x4438C089)
flt("main_loop", R, 0x64C, 9 * A, 16.0)
# --- every sprite and text: squeeze about its anchor
spare("main_loop", 0xB76D4, (0xC03F0E5C, 0x8ED8), 0x1A68, S, 0x534D445F)
# the left (96) and right (544) anchors move out, so the HUD keeps its 16:9 distance to the screen edge
W = [0x418200DC, 0x3C60804F, 0x386372C4, 0x80030000, 0x2C000000, 0x41820018, 0x3C60804F, 0x386372C8, 0xA8030000, 0x7C00F000, 0x418200B4]
LEFT = round(96 / K); RIGHT = 640 - LEFT
NEW = [W[0],               # beq: 4:3, nothing to do
       0x48000028,         # b past this block (it only skipped setting the same anchor twice)
       0x7FC0F378,         # mr r0,r30
       0x2C1E0060, 0x40820008, 0x38000000 | LEFT,     # cmpwi r30,96;  bne +8; li r0,LEFT
       0x2C1E0220, 0x40820008, 0x38000000 | RIGHT,    # cmpwi r30,544; bne +8; li r0,RIGHT
       0x6C008000, 0x4E800020]                        # xoris r0,r0,0x8000; blr
for i, (o, n) in enumerate(zip(W, NEW)):
    if o != n: word("main_loop", T, 0xB7668 + 4 * i, n, o)
word("main_loop", T, 0xB76B0, 0x48000001 | (0xB7670 - 0xB76B0 & 0x3FFFFFC), 0x6FC08000)   # bl: adjusted anchor
flt("main_loop", R, 0xAAC0, S, 0.75)                  # save prompt, boot logo
flt("main_loop", R, 0xB7C4, K * 4 / 3, 0x3FAAAAAA)    # minimap depth mask
for e, w in ((0, 853.333313), (2, 739.008362)):       # speech boxes: screen width, right margin, centre
    b = 0x84974 + 0x28 * e
    for i, v in ((0, w), (6, w - 16), (8, w / 2)):
        word("main_loop", D, b + 4 * i, f(v * K if i != 6 else w * K - 16), f(v))
    word("main_loop", D, b + 8, f(853.333313 * K), f(853.333313))
# full-screen shades: wide enough even when squeezed
flt("main_loop", R, 0xAA50, 160, 80.0)                   # behind the pause menu
flt("main_loop", R, 0x9D80, 160, 128.0)                  # fades
# --- menus
flt("sel_ngc", R, 0x4C4, 0.99996597 / K, 0.99996597)  # picture-shaped wipe
flt("sel_ngc", R, 0x5C4, 0.65999997 / K, 0.65999997)  # story slot frames
word("sel_ngc", R, 0x554, 0x6420E09C, 0x3812EEC8)
flt("sel_ngc", R, 0xB90, 0.86603516 / K, 0.86603516)  # controller test
# --- main game: View Stage camera (4:3 even in the game's 16:9)
flt("main_game", R, 0xB44, A, 4 / 3)
# --- story stage select: drawn as plain 4:3, stretched even in the game's own 16:9. While it shows, widen the 2D
# view instead (640 -> 640/(4/3)*A around the middle) and let the sprites' own squeeze rest. Home: an unused function.
SEEN = 0x80912EE0            # main_game: stage select is on screen
CAVE, CALL = at("main_loop", T, 0x26940), at("main_loop", T, 0x2D2F0)
OLD = [0x9421FFF0, 0x7C0802A6, 0x90010014, 0x93E1000C, 0x7C7F1B78, 0x881F0004, 0x7C000774, 0x28000008, 0x41810100, 0x3C60803D, 0x386376E4, 0x5400103A, 0x7C63002E, 0x7C6903A6, 0x4E800420, 0x3C60803C, 0x38638FD8, 0xC0030000, 0xD01F0030, 0xD01F002C, 0x3C60803C, 0x38638FDC, 0xC0030000, 0xD01F0034, 0x4BDE8D95, 0xA87F0026, 0x4BDE98A9, 0xA87F0024, 0x4BDE982D, 0x387F002C, 0x389F002C, 0x4BDE96BD, 0xC03F002C, 0x3C60803C, 0x38638FE0, 0xC0030000, 0xEC010032, 0xD01F002C, 0xC03F0030, 0x3C60803C, 0x38638FE0, 0xC0030000, 0xEC010032, 0xD01F0030, 0xC03F0034, 0x3C60803C, 0x38638FE0, 0xC0030000, 0xEC010032, 0xD01F0034, 0x48000058, 0x881F0001, 0x7C000774, 0x2C000005, 0x41820048, 0x3C60803C, 0x38638FD8, 0xC0030000, 0xD01F0030, 0xD01F002C, 0x3C60803C, 0x38638FDC, 0xC0030000, 0xD01F0034, 0x4BDE8CF5, 0xA87F0026, 0x4BDE9809, 0xA87F0024, 0x4BDE978D, 0x387F002C, 0x389F002C, 0x4BDE961D, 0x83E1000C, 0x80010014, 0x7C0803A6, 0x38210010, 0x4E800020]
SQ = at("main_loop", D, 0x1A68)
ha = lambda a: (a + 0x8000 >> 16) & 0xFFFF
lo = lambda a: a & 0xFFFF
FL = CAVE + 4 * 22        # constants: left, right, S, 1
br = lambda src, dst, link=0: 0x48000000 | (dst - src & 0x3FFFFFC) | link
hook = [0x3C80804F, 0x8004EFBC,                                # lis r4,0x804F; lwz r0,-0x1044(r4): sub mode
        0x3CC00000 | ha(FL), 0x38C60000 | lo(FL),              # r6 = constants
        0xC0060008,                                            # lfs f0,S
        0x2C000058, 0x40820024,                                # cmpwi r0,0x58 (scenario); bne out
        0x3CA00000 | ha(SEEN), 0x80A50000 | lo(SEEN),          # lwz r5,SEEN
        0x2C050000, 0x41820014,                                # cmpwi r5,0; beq out
        0xC0660000, 0xC0860004, 0xC006000C,                    # lfs f3,left; lfs f4,right; lfs f0,1
        0x60000000,
        0x3CA00000 | ha(SQ), 0xD0050000 | lo(SQ)]              # out: stfs f0,the sprite squeeze
hook.append(br(CAVE + 4 * len(hook), 0x80017C60))              # b C_MTXOrtho
hook += [0x60000000] * (22 - len(hook)) + [f(320 - 320 / S), f(320 + 320 / S), f(S), f(1.0)]
BALL = CAVE + 4 * len(hook)     # the 3D stage preview on that screen has its own projection: squeeze it too
hook += [0x3C800000 | ha(FL), 0xC0040000 | lo(FL + 8),         # lis r4; lfs f0,S
         0xC0230004, 0xEC210032, 0xD0230004,                   # x scale *= S
         0xC0230008, 0xEC210032, 0xD0230008]                   # x offset *= S
hook.append(br(CAVE + 4 * len(hook), 0x80059D30))
# sprites the game never corrects for 16:9 (stretched there too): plain text, Billiards' art, the pause menu.
# Called by the sprite routine (r30 sprite, r31 its flags): give them the anchor every other sprite has.
RAW = CAVE + 4 * len(hook)
def when(cond, pivot):                                         # li r4,pivot; b<cond> set
    hook.extend([0x38800000 | pivot, (CAVE, len(hook) + 1, cond)])
hook += [0x57E001CF, 0x4C820020,                               # already has the flag: return non-zero
         0x807E0038, 0x3CA08030, 0x60A54D48, 0x7C032800]       # r3 = draw function; is it the pause menu's?
when(0x41820000, 320)
hook += [0x2C030000, 0x4C820020,                               # another draw function: leave it, r0 = 0
         0x887E0000, 0x2C030000]                               # type 0, text
when(0x41820000, 320)
hook += [0x2C030001, 0x4C820020, 0x887E003C, 0x2C030008]       # type 1, bitmap: file 8, Billiards
when(0x41820000, 96)
hook += [0x4E800020]                                           # anything else: leave it, r0 = 0 is still set
SET = len(hook)
hook += [0xB09E0012, 0x67FF0100, 0x38000001, 0x4E800020]       # sth r4,anchor; oris r31,0x100; li r0,1; blr
hook = [h if isinstance(h, int) else h[2] | 4 * (SET - h[1]) for h in hook]
assert len(hook) <= len(OLD)
for i, (o, n) in enumerate(zip(OLD, hook)): out.append((CAVE + 4 * i, n, o))
out.append((at("main_loop", T, 0xB1C18), br(at("main_loop", T, 0xB1C18), RAW, 1), 0x57E001CE))
out.append((CALL, br(CALL, CAVE, 1), br(CALL, 0x80017C60, 1)))
CALL = at("main_game", T, 0xE828)
out.append((CALL, br(CALL, BALL, 1), br(CALL, 0x80059D30, 1)))
# --- party games
dbl("boat", R, 0xFA0, K * 4 / 3, 1.3333333333333333)
dbl("dogfight", R, 0x520, S, 0.75)
spare("dogfight", 0xD908, (0xC03F0100, 0x4C8), 0x4B4, S, 0x0A457272)
flt("mini_fight2", R, 0x904, S, 0.75)
spare("pilot2", 0xE594, (0xC03E00A8, 0x3D0), 0x678, S, 0x0A457272)
spare("rel_mini_billiards", 0x200D4, (0xC03F3898, 0xDA0), 0x17C, S, 0x0A457272)
word("rel_mini_billiards", T, 0x20468, out[-1][1], 0xC03F3898)
flt("rel_mini_billiards", R, 0x4650, 0.015 / K, 0.015)
flt("tennis", R, 0x4C0, 853.333313 * K, 0x44555555)
flt("tennis", R, 0x4C4, A, 16 / 9)
flt("tennis", R, 0x4CC, 739.00836 * K, 0x4438C089)
flt("rel_mini_futsal", R, 0xC34, A, 16 / 9)

name = f"Ultrawide {A:g}:1"
open(sys.argv[1], "w").write(f"[OnFrame]\n${name}\n" + "".join(f"0x{a:08X}:dword:0x{n:08X}:0x{o:08X}\n" for a, n, o in out) + WIDE
    + f"[OnFrame_Enabled]\n${name}\n[Video_Settings]\nAspectRatio = 3\n")
if __name__ == "__main__": print(len(out) + 1, "lines")
