# gen.py <out.ini>: Mario Power Tennis, PAL GOMP01 rev 0, 2.4:1. Needs LLVM (llvm-mc, llvm-objcopy) in PATH.
# For another screen shape change ASP; only 2.4 was tested.
import struct,subprocess,sys,tempfile
def asm(src):
    d=tempfile.mkdtemp(); o,b=d+'/o',d+'/b'
    subprocess.run(['llvm-mc','-triple=powerpc-unknown-elf','-mcpu=750','-filetype=obj','-o',o],input=src.encode(),check=True)
    subprocess.run(['llvm-objcopy','-O','binary','-j','.text',o,b],check=True); return open(b,'rb').read()
def c2(addr,src):
    """Gecko C2 code: run src in place of the instruction at addr"""
    b=asm(src); b+=b'\0'*4 if len(b)%8==4 else b'\x60\0\0\0'+b'\0'*4
    return ['%08X %08X'%(0xC2000000|addr&0x1ffffff,len(b)//8)]+['%08X %08X'%x for x in struct.iter_unpack('>II',b)]
ASP=2.4; K=ASP/(4/3)
h=lambda v:struct.pack('>f',v).hex()
# match HUD: two teams, drawn at x = -180*side and +180*side; side (1 or -1, at 0x128 of the caller's stack) follows the server
TEAM1=[0x80424314,0x80424594,0x8042481c,0x80424ae0,0x80424d6c,0x80424fdc,0x80425268,0x80425518]
TEAM2=[0x804257dc,0x80425a58,0x80425ce0,0x80425fac,0x8042623c,0x804264b0,0x8042673c,0x804269e4]
FULL =[0x80018588]
# rally statistics after a point (x = -190)
LEFT =[0x80428010,0x8042828c,0x80428540,0x804287d8,0x80428a48,0x80428cbc]
RIGHT=[]
# full-screen pictures that must not be mirrored: the title screen (black sides instead)
PLAIN=[0x8042a3dc]
C=[]
# 3D cameras: aspect 1.218 (4:3) -> match camera 2.4 (also stored, culling reads it); others keep the original's shape, in line with the 2D
C+=c2(0x8001230C,f'''
 lwz 9,0xdc(30)
 lis 0,0x3f9b
 ori 0,0,0xe76d
 lfs 2,0xdc(30)
 cmpw 7,9,0
 bne 7,2f
 lis 9,0x8029
 addi 9,9,-0x6240
 cmpw 7,9,30
 bne 7,1f
 lis 0,0x{h(ASP)[:4]}
 ori 0,0,0x{h(ASP)[4:]}
 stw 0,0xdc(30)
 lfs 2,0xdc(30)
 b 2f
1: lis 0,0x{h(1.218*K)[:4]}
 ori 0,0,0x{h(1.218*K)[4:]}
 lwz 9,0xdc(30)
 stw 0,0xdc(30)
 lfs 2,0xdc(30)
 stw 9,0xdc(30)
2:
''')
# 2D cameras (C_MTXFrustum): widen left/right; the caller says which edge the widget belongs to
def table(l,mode): return ''.join(f' .long 0x{a+4:08x}\n .long {mode}\n' for a in l)
C+=c2(0x80066C14,f'''
 mflr 12
 bl 1f
1: mflr 10
 mtlr 12
 addi 10,10,tab-1b
 lfs 9,-4(10)
 mr 11,10
2: lwzu 9,8(11)
 cmpwi 9,0
 beq 3f
 cmpw 9,12
 bne 2b
3: lwz 9,4(11)
 cmpwi 9,3
 beq 9f
 fsubs 0,4,3
 fmuls 0,0,9
 cmpwi 9,0
 beq 6f
 cmpwi 9,4
 beq 7f
 cmpwi 9,5
 beq 8f
 lwz 11,0x128(1)
 xor 9,9,11
 cmpwi 9,0
 bgt 7f
 b 8f
6: fmuls 3,3,9
 fmuls 4,4,9
 b 9f
7: fadds 4,3,0
 b 9f
8: fsubs 3,4,0
9: fsubs 9,4,3
 b 10f
 .long 0x{h(K)}
tab: .long 0,0
{table(TEAM1,2)}{table(TEAM2,-2)}{table(FULL,3)}{table(LEFT,4)}{table(RIGHT,5)} .long 0,0
10:
''')
# centred strips and dark panels exactly 640 wide (Versus): just longer
# picture of the old screen in menu fades (half size 291.92 x 224): already wide, so full width
# full-screen quads (583.835 x 448): remember the matrix, then draw mirrored copies left and right
C+=c2(0x80097D08,f"""
 mflr 12
 li 11,0
 cmpwi 4,0
 bne 1f
 {"".join(f' lis 9,0x{(a+4)>>16:x}{chr(10)} ori 9,9,0x{(a+4)&0xffff:x}{chr(10)} cmpw 9,12{chr(10)} beq 1f{chr(10)}' for a in PLAIN)}
 lwz 10,0(3)
 lis 9,0x4420
 cmpw 10,9
 bne 2f
 lwz 10,0xc(3)
 cmpwi 10,0
 bne 2f
 lwz 10,0x2c(3)
 lis 9,0xc3c8
 cmpw 10,9
 bne 2f
 lis 9,0x{h(640*K)[:4]}
 stw 9,0(3)
2: lwz 10,0(3)
 lis 9,0x4391
 ori 9,9,0xf572
 cmpw 10,9
 bne 3f
 lwz 10,0x14(3)
 lis 9,0x4360
 cmpw 10,9
 bne 3f
 lis 9,0x{h(583.835/2*K)[:4]}
 ori 9,9,0x{h(583.835/2*K)[4:]}
 stw 9,0(3)
3: lwz 10,0(3)
 lis 9,0x4411
 ori 9,9,0xf572
 cmpw 10,9
 bne 1f
 lwz 10,0x14(3)
 lis 9,0x43e0
 cmpw 10,9
 bne 1f
 mr 11,3
1: lis 12,0x8000
 stw 11,0x17f0(12)
 .long 0x3D20CC00
""")
# setup screen: the small 3D court sits in the left half of the picture; keep its distance to the middle
C+=c2(0x80012218,f"""
 lfs 1,0xb8(30)
 lwz 9,0xc0(30)
 lis 0,0x43a0
 cmpw 9,0
 bne 1f
 lis 9,0x8041
 lwz 9,0x4b70(9)
 lis 0,0x4bbf
 ori 0,0,0xd665
 cmpw 9,0
 bne 1f
 lwz 9,0xb8(30)
 cmpwi 9,0
 bne 1f
 lis 9,0x{h(160*(1-1/K))[:4]}
 ori 9,9,0x{h(160*(1-1/K))[4:]}
 stw 9,8(1)
 lfs 1,8(1)
1:
""")
# literals in the two overlays, each group only while its overlay is loaded: title bar of the menus and of the pause menu, corner callouts (x 310/410)
def lits(guard,val,l): return ['%08X %08X'%(0x20000000|guard&0x1ffffff,val)]+['%08X %s'%(0x04000000|a&0x1ffffff,h(v).upper()) for a,v in l]+['E2000001 80008000']
E=583.835/2*(K-1)
C+=lits(0x80456C10,0x44200000,[(0x80456C10,640*K)])+lits(0x804F3CD8,0x44200000,[(0x804F3CD8,640*K)])
C+=lits(0x804F2E08,0xC39B0000,[(0x804F2E0C,310+E),(0x804F2E1C,-410-E),(0x804F2E20,410+E),(0x804F2E08,-310-E)])
def draw(fn): return c2(fn,f'''
 lis 12,0x8000
 lwz 11,0x17f0(12)
 cmpwi 11,0
 bne 1f
 stwu 1,-8(1)
 b 9f
1: stwu 1,-0x20(1)
 mflr 0
 stw 0,0x24(1)
 stmw 28,0x10(1)
 mr 31,11
 li 0,0
 stw 0,0x17f0(12)
 lis 30,0x{fn>>16:04x}
 ori 30,30,0x{fn&0xffff:04x}
 mtlr 30
 blrl
 lwz 29,0x264(13)
 lis 28,0x8009
 ori 28,28,0x7d08
 lis 12,0x8009
 ori 12,12,0x16d0
 mtlr 12
 li 3,0
 blrl
 lfs 12,0(31)
 fneg 13,12
 stfs 13,0(31)
 lfs 0,12(31)
 fadds 0,0,12
 stfs 0,12(31)
 bl 5f
 lfs 13,0(31)
 lfs 0,12(31)
 fadds 0,0,13
 fadds 0,0,13
 stfs 0,12(31)
 bl 5f
 lfs 13,0(31)
 lfs 0,12(31)
 fsubs 0,0,13
 stfs 0,12(31)
 fneg 13,13
 stfs 13,0(31)
 stw 29,0x264(13)
 lwz 0,0x654(13)
 ori 0,0,4
 stw 0,0x654(13)
 mr 3,31
 li 4,0
 mtlr 28
 blrl
 lmw 28,0x10(1)
 lwz 0,0x24(1)
 mtlr 0
 addi 1,1,0x20
 blr
5: mflr 0
 stw 0,8(1)
 mr 3,31
 li 4,0
 mtlr 28
 blrl
 mtlr 30
 blrl
 lwz 0,8(1)
 mtlr 0
 blr
9:
''')
C+=draw(0x8001E430)+draw(0x8001E4A4)
open(sys.argv[1],'w').write('[Video_Settings]\nAspectRatio = 3\n[Gecko]\n$Ultrawide 2.4:1 [nic, after Ralf and gamemasterplc]\n'+'\n'.join(C)+'\n[Gecko_Enabled]\n$Ultrawide 2.4:1\n[Gecko_Disabled]\n$16:9 Widescreen\n'); print(len(C)*8,'bytes')
