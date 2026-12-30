# gen.py <out.ini>: build RMCP01r0.ini (ultrawide code) for an aspect. All addresses: PAL disc RMCP01 rev 0
import math,struct,sys
import keystone as K   # pip install keystone-engine
ks=K.Ks(K.KS_ARCH_PPC,K.KS_MODE_PPC32|K.KS_MODE_BIG_ENDIAN)
W=1088                       # canvas width: 456 x 2.4 = 1094, rounded to a multiple of 64 like 832, else blur textures leave a band at the right edge
k=W/832
h=lambda v:struct.pack('>f',v).hex().upper()
def asm(t):
    out=[]
    e,_=ks.asm('\n'.join(l.split('#')[0] for l in t.strip().split('\n')),0)
    return struct.unpack(f'>{len(e)//4}I',bytes(e))
def c2(addr,t):              # Gecko C2: insert code at addr
    w=list(asm(t)); 
    if len(w)%2==0: w.append(0x60000000)
    w.append(0)
    return [f'C2{addr&0x1ffffff:06X} {len(w)//2:08X}']+[f'{w[i]:08X} {w[i+1]:08X}' for i in range(0,len(w),2)]
def w32(addr,v): return [f'04{addr&0x1ffffff:06X} {v}']
C=[]
C+=w32(0x802A3EF4,f'{W:04X}01C8')+w32(0x802A3EF8,h(608/W))                   # EGG::Screen 16:9 canvas: camera, culling, effects
for a in(0x80897D50,0x80897D64): C+=w32(a,h(W))                               # UI canvas width
for a in(0x80897D5C,0x80897D70,0x80897D88): C+=w32(a,h(608/W))
for a in(0x80897D60,0x80897D74): C+=w32(a,h(W/608))
hx=lambda v:struct.unpack('>I',struct.pack('>f',v))[0]
def lf(f,v): x=hx(v); return f'lis 12,{x>>16}\n'+(f'ori 12,12,{x&0xffff}\n' if x&0xffff else '')+f'stw 12,8(1)\nlfs {f},8(1)\n'
# nw4r::lyt::Picture::__ct, last instructions: full-screen pictures (800..1000 x 300+) get wider, edge pixels repeat
PIC=c2(0x8007AEB8,'''lwz 11,0x4c(31)
lwz 10,0x50(31)
lis 12,0x4448        # 800.0
cmpw 11,12
blt 9f
lis 12,0x447a        # 1000.0
cmpw 11,12
bgt 9f
lis 12,0x4307        # 135.0
cmpw 10,12
blt 9f
'''.replace('9f','end')+lf(3,round(k,4))+'''lfs 0,0x4c(31)
fmuls 0,0,3
stfs 0,0x4c(31)
lbz 10,0xe9(31)
lwz 11,0xec(31)
cmpwi 10,0
beq end
'''+lf(4,0.5)+'''mtctr 10
loop:
lfs 0,0(11)
lfs 1,8(11)
fadds 2,0,1
fmuls 2,2,4
fsubs 0,0,2
fsubs 1,1,2
fmadds 0,0,3,2
fmadds 1,1,3,2
stfs 0,0(11)
stfs 1,8(11)
lfs 0,16(11)
lfs 1,24(11)
fadds 2,0,1
fmuls 2,2,4
fsubs 0,0,2
fsubs 1,1,2
fmadds 0,0,3,2
fmadds 1,1,3,2
stfs 0,16(11)
stfs 1,24(11)
addi 11,11,32
bdnz loop
end:
mr 3,31''')
HEAP=w32(0x8059E2F4,'3C600006')   # MenuModelMgr::Init, 1 player: model preview heap 256 -> 384 KB (previews are wider)
# ControlLoader::LoadVariant, 16:9 branch: x of every UI control
#  race: controls at the edges move out by the canvas growth, 4-player ones (208 = quarter centre) scale, the rest stays
#  menus: where the 16:9 x differs from the 4:3 x the designers had compensated for the width; do the same
S=(W-832)/2
fw=lambda v:'.long 0x'+h(v)+'\n'
POS=c2(0x805C33C0,"""mflr 12
bl over
"""+fw(S)+fw(208*(k-1))+fw(1/k)+"""over:
mflr 11
mtlr 12
lfs 0,0x20(4)
lwz 6,0x20(4)
clrlwi 7,6,1
lis 8,0x809c
lwz 8,-0x28d0(8)     # Raceinfo instance, only set in a race
cmpwi 8,0
bne race
lwz 8,0x0c(4)
cmpw 8,6
beq out
lis 8,0x4260         # 56.0: only the player-count buttons of the main menu
cmpw 7,8
bge out
lfs 1,8(11)
fmuls 0,0,1
b out
race:
lis 8,0x433c         # 188.0, one-player timer
cmpw 7,8
beq edge
lis 8,0x4343         # 195.0
cmpw 7,8
blt out
lis 8,0x4350         # 208.0
cmpw 7,8
bne edge
addi 11,11,4
edge:
lfs 1,0(11)
cmpwi 6,0
bge plus
fneg 1,1
plus:
fadds 0,0,1
out:
""")
EXTRA=[]
EXTRA+=POS
EXTRA+=HEAP
# Same patches as Dolphin [OnFrame] writes, which need no cheat engine (Retro Rewind crashes with Gecko codes on).
# The inserted routines go where the disc keeps its debugger monitor (TRKSaveExtended1Block.., 0x328 bytes, never run).
CAVE,CEND=0x8001CDD0,0x8001D0F8
CAVE2,CEND2=0x8001DB40,0x8001E180   # same debugger: read/write memory and registers
def onframe():
    p=[];cur=CAVE;end=CEND;hooks=[];J=[(0x8007AEB8,0x7FE3FB78,PIC),(0x805C33C0,0xC0040020,POS)]+CAMHOOK
    for l in C+EXTRA_W: a,v=l.split(); p.append((0x80000000|int(a,16)&0x1ffffff,int(v,16),None))
    for addr,orig,code in J:
        w=[int(x,16) for l in code[1:] for x in l.split()]
        while w[-1] in(0,0x60000000): w.pop()
        if cur+4*len(w)+4>end: cur,end=CAVE2,CEND2
        hooks.append((addr,0x48000000|(cur-addr)&0x3fffffc,orig))
        for x in w:
            if x==0x0EAD0000: x=0x48000000|(0x805C33F8-cur)&0x3fffffc   # skip the original stores
            p.append((cur,x,None)); cur+=4
        p.append((cur,0x48000000|(addr+4-cur)&0x3fffffc,None)); cur+=4
    assert cur<=end,hex(cur)
    return [f'0x{a:08X}:dword:0x{v:08X}'+(f':0x{o:08X}' if o is not None else '') for a,v,o in p+hooks]
# --split: two players side by side instead of one above the other
SPLIT_W=[(0x80566F1C,'54E4FC7E'),(0x80566F2C,'C8C41538'),(0x80566F3C,'EC821828'),(0x80566F40,'EC003028'),(0x80566F44,'ECC40032')]  # GameScreen::CalcDimensions, 2 screens: half the width, not the height
fx=lambda v:hx(v)>>16
arg=lambda n,d:float(sys.argv[sys.argv.index(n)+1]) if n in sys.argv else d
HUD=arg('--hud',.85)
# The game's 2-player camera (37 degrees, further away) is made for wide flat halves: in a tall half it looks zoomed in.
# Use the camera of 1 and 4 players, and widen its vertical field of view (55, battle 45) until the half shows as much
# to the left and right as a view of shape SHAPE does, 832/456 = one player's or a quarter's in the original game.
SHAPE=arg('--shape',832/456)
vert=lambda f:2*math.degrees(math.atan(math.tan(math.radians(f/2))*SHAPE/(W/2/456)))
# Kart::Link::GetCameraParamBin, called when a race sets up its cameras (the file itself is loaded at boot, before patches work): 9 rows of 4 cameras (fov, distance, height, target height),
# 1/4 players 4:3, 1/4 players 16:9, 2 players 4:3, 2 players 16:9. Copy the 2nd over the 4th.
CAM=f"""lwz 5,0x1940(5)      # kartCameraParam.bin; r0, r3, r4 are in use
li 10,9
mtctr 10
mr 9,5
row:
lwz 11,0x14(9)
stw 11,0x34(9)
lwz 11,0x18(9)
stw 11,0x38(9)
lwz 11,0x1c(9)
stw 11,0x3c(9)
lwz 11,0x10(9)
lis 12,0x{fx(50):x}
cmpw 11,12
lis 12,0x{fx(vert(55)):x}
bgt wide
lis 12,0x{fx(vert(45)):x}
wide:
stw 12,0x30(9)
addi 9,9,0x40
bdnz row
"""
SPLIT=f"""lis 8,0x809c
lwz 8,-0x28d0(8)     # in a race?
cmpwi 8,0
beq no
lwz 6,0x24(3)        # variant name, last 4 letters
lhz 7,0(4)
add 6,6,7
end:
lbz 7,0(6)
addi 6,6,1
cmpwi 7,0
bne end
lwz 7,-5(6)
lis 8,0x3244         # "Wipe1P"2Div, Wipe2P2Div: colour wipe over one player's half
ori 8,8,0x6976
cmpw 7,8
beq wipe
lis 8,0x5f32         # "_2_0", "_2_1"
ori 8,8,0x5f30
subf 8,8,7
cmplwi 8,1
ble player
lis 8,0x6170         # "ap_2": the shared map, middle of the screen
ori 8,8,0x5f32
cmpw 7,8
beq map
lwz 7,-9(6)
lis 8,0x696f         # "ion_"line: turn the dividing line upright
ori 8,8,0x6e5f
cmpw 7,8
bne no
lwz 7,0x20(4)
lwz 9,0x24(4)
lis 10,0x3b24        # 800x1 line: 2 wide, 456 high
lis 6,0x43e4
b store
wipe:
lwz 9,0x24(4)
lis 7,0x{fx(-W/4)&0xffff:x}
cmpwi 9,0
bge first
lis 7,0x{fx(W/4):x}
first:
li 9,0
lis 10,0x3f00
lis 6,0x3f80
b store
map:
li 7,0
lwz 9,0x24(4)
b rest
player:
lwz 7,0x20(4)
lwz 9,0x24(4)
or 10,7,9
rlwinm. 10,10,1,0,30
beq no               # follows a kart: left alone
mflr 12
bl over2
"""+fw(20)+fw(114)+fw((W-832)/2-W/4)+fw(W/4)+fw(195)+fw(370)+fw(HUD)+"""over2:
mflr 11
mtlr 12
lfs 0,0x20(4)
lfs 1,0x24(4)
lfs 2,16(11)
fabs 3,0
fcmpu 0,3,2
blt centre
lfs 2,8(11)
cmpwi 7,0
bge right
fneg 2,2
right:
fadds 0,0,2
centre:
lfs 2,12(11)
lfs 3,0(11)          # 20: closer than this to the middle of the half = centred
lfs 4,4(11)          # 114: from the middle of a flat half to the middle of the screen
cmpwi 8,0
bne second
fsubs 0,0,2
fsubs 1,1,4
b local
second:
fadds 0,0,2
fadds 1,1,4
local:               # 1 = y inside the half; keep the distance to its top or bottom
fabs 2,1
fcmpu 0,2,3
blt done
fneg 3,3
fcmpu 0,1,3
blt low
fadds 1,1,4
b done
low:
fsubs 1,1,4
cmpwi 8,0
beq done
cmpwi 7,0
ble done
lfs 2,20(11)         # second player's lap counter: top right, like the first player's
fadds 1,1,2
done:
stfs 0,4(5)
stfs 1,8(5)
lfs 2,24(11)         # smaller, like four players'
lfs 0,0x2c(4)
fmuls 0,0,2
stfs 0,0x10(5)
lfs 0,0x30(4)
fmuls 0,0,2
stfs 0,0x14(5)
lwz 10,0x10(5)
lwz 6,0x14(5)
b tail
rest:
lwz 10,0x2c(4)
lwz 6,0x30(4)
store:
stw 7,4(5)
stw 9,8(5)
tail:
lwz 8,0x28(4)
stw 8,0xc(5)
stw 10,0x10(5)
stw 6,0x14(5)
.long 0x0EAD0000
no:
"""
EXTRA_W=HEAP; CAMHOOK=[]
if '--split' in sys.argv:
    EXTRA_W=HEAP+sum((w32(a,v) for a,v in SPLIT_W),[])
    CAMHOOK=[(0x80592834,0x80A51940,c2(0x80592834,CAM))]
    pre=[f'{x:08X}' for x in asm(SPLIT)]; body=[x for l in POS[1:] for x in l.split()]
    if len(pre)%2: pre.append('60000000')
    b=pre+body; POS=POS[:1]+[f'{b[i]} {b[i+1]}' for i in range(0,len(b),2)]
N='$Ultrawide 2.4:1'; B='$No distance blur'
if __name__=='__main__':
    if '--gecko' in sys.argv: t=f'[Gecko]\n{N}\n'+'\n'.join(C+PIC+EXTRA)+f'\n[Gecko_Enabled]\n{N}\n'
    # distance blur off: it draws shifted soft copies of the scenery, seen as ghosting (Retro Rewind does the same)
    else: t=f'[OnFrame]\n{N}\n'+'\n'.join(onframe())+f'\n{B}\n0x80258184:dword:0x00000030\n[OnFrame_Enabled]\n{N}\n{B}\n'
    t+='[Video_Settings]\nAspectRatio = 3\n'
    open(sys.argv[1],'w').write(t); print(t)
