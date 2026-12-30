# gen.py <out.ini> [S]: build GP7E01r1.ini from gamemasterplc's 16:9 code (16x9.txt). Addresses: US disc GP7E01 rev 1
# S = picture width / 4:3 width: 1.8 is 2.4:1. Only 1.8 was tested
import os,struct,sys
from keystone import *   # pip install keystone-engine
ks=Ks(KS_ARCH_PPC,KS_MODE_PPC32|KS_MODE_BIG_ENDIAN)
S=float(sys.argv[2]) if len(sys.argv)>2 else 1.8
h=lambda v:struct.pack('>f',v).hex().upper()
X=lambda x:288+(x-288)*S            # 4:3 position -> same spot measured from the centre, spread by S
src=[l.split() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'16x9.txt')) if l.strip()]
# split in codes
C=[];i=0
while i<len(src):
    n=int(src[i][1],16) if src[i][0][:2]=='C2' else 0
    C.append(src[i:i+1+n]); i+=1+n
hi=lambda v:h(v)[:4]
def sub(c,m):
    o=[]
    for a,b in c:
        for k,v in m.items(): a=a.replace(k,v); b=b.replace(k,v)
        o.append([a,b])
    return o
out=[]
for c in C:
    a=c[0][0]
    if a=='C20BD108': c=sub(c,{'3B2A':hi(2/(576*S)),'BF40':hi(-1/S)})
    elif a=='042F3E30': c=[[a,h(640*S)]]
    elif a=='042F3ED0': c=[[a,h(576*S)]]
    elif a[:2]=='C2': c=sub(c,{'3FAB':hi(S),'C2C0':hi(X(0)),'3F99':hi(.9*S),'3F2B':hi(S/2),'4295':hi(X(128)),'C2D0':hi(X(-8))})
    elif a=='044E73F0': c=[[a,h(104+X(0))]]
    elif a=='044E7318': c=[[a,h(X(58))]]
    elif a=='044E735C': v=struct.unpack('>f',bytes.fromhex(c[0][1]))[0]; c=[[a,h(288+(v-288)/1.33333*S)]]
    out+=c
# rules screens (instdll) and results screens (resultdll, resultsdll): the three background models are only as wide as 4:3.
# Hooked in Hu3DModelScaleSet, by calling code (these modules do not always load at the same address): the word 386002D0
# follows the third of the three calls, which are 0x30 apart. No other module has that
def bg():
    s=int(h(S),16)
    a="mflr 12\nlis 0,0x3860\nori 0,0,0x2D0\n"+''.join(f"lwz 11,{o}(12)\ncmpw 11,0\nbeq w\n" for o in (0,0x30,0x60))+f"""b e
w:
lis 11,{s>>16:#x}
ori 11,11,{s&0xffff:#x}
stw 11,-8(1)
lfs 0,-8(1)
fmuls 1,1,0
e:
stwu 1,-16(1)"""
    b=bytes(ks.asm(a)[0]).hex().upper(); w=[b[k:k+8] for k in range(0,len(b),8)]
    if len(w)%2==0: w.append('60000000')
    w.append('00000000'); return [['C2027364','%08X'%(len(w)//2)]]+[w[k:k+2] for k in range(0,len(w),2)]
out+=bg()
# scores and timers of the top row go to the screen edges (drawn position only, the game keeps its own)
def hud(addr,load,yl,end,s=4):
    a=f"""{load}
lfs 2,{yl}
lis {s},0x42A0
stw {s},-8(1)
lfs 0,-8(1)
fcmpu 0,2,0
bgt e
lis {s},0x4390
stw {s},-8(1)
lfs 0,-8(1)
fsubs 2,1,0
fabs 3,2
lis {s},0x4240
stw {s},-8(1)
lfs 0,-8(1)
fcmpu 0,3,0
ble e
lis {s},{int(hi(288*(S-1)),16):#x}
ori {s},{s},{int(h(288*(S-1))[4:],16):#x}
stw {s},-8(1)
lfs 0,-8(1)
fneg 3,0
fsel 0,2,0,3
fadds 1,1,0
e:
{end}"""
    b=bytes(ks.asm(a.strip())[0]).hex().upper(); w=[b[k:k+8] for k in range(0,len(b),8)]
    if len(w)%2==0: w.append('60000000')
    w.append('00000000'); return [['C2'+addr,'%08X'%(len(w)//2)]]+[w[k:k+2] for k in range(0,len(w),2)]
out+=hud('073A2C','lfs 1,0x3C(31)','0x40(31)','')
out+=hud('073A64','lfs 1,0x3C(31)','0x40(31)','')
out+=hud('073AD4','lfs 1,0x3C(31)','0x40(31)','')
out+=hud('049060','','0x10(1)','lfs 2,0x10(1)')
out+=hud('075108','lfs 1,8(31)','0xC(31)','')
# icons that minigames (overlays 7..96) put beside those scores by themselves
def icons():
    d=int(h(288*(S-1)),16)
    a=f"""mflr 4
lis 5,0x804D
ori 5,5,0xCFA0
cmplw 4,5
blt e
lis 5,0x802F
lwz 5,0x2F3C(5)
addi 5,5,-7
cmplwi 5,0x59
bgt e
lis 4,0x4248
stw 4,-8(1)
lfs 0,-8(1)
fcmpu 0,2,0
blt e
lis 4,0x428C
stw 4,-8(1)
lfs 0,-8(1)
fcmpu 0,2,0
bgt e
lis 4,0x4390
stw 4,-8(1)
lfs 0,-8(1)
fsubs 4,1,0
fabs 3,4
lis 4,0x4240
stw 4,-8(1)
lfs 0,-8(1)
fcmpu 0,3,0
ble e
lis 4,{d>>16:#x}
ori 4,4,{d&0xffff:#x}
stw 4,-8(1)
lfs 0,-8(1)
fneg 3,0
fsel 0,4,0,3
fadds 1,1,0
e:
stwu 1,-16(1)"""
    b=bytes(ks.asm(a)[0]).hex().upper(); w=[b[k:k+8] for k in range(0,len(b),8)]
    if len(w)%2==0: w.append('60000000')
    w.append('00000000'); return [['C20107DC','%08X'%(len(w)//2)]]+[w[k:k+2] for k in range(0,len(w),2)]
out+=icons()
# player panels on the boards: pinned to the edges instead of spread. x += clamp(2*(x-288), +-288*(S-1))
def pin(addr,load):
    d=int(h(288*(S-1)),16)
    a=f"""{load}
lis 4,0x4390
stw 4,-8(1)
lfs 0,-8(1)
fsubs 2,1,0
fadds 2,2,2
lis 4,{d>>16:#x}
ori 4,4,{d&0xffff:#x}
stw 4,-8(1)
lfs 0,-8(1)
fabs 3,2
fcmpu 0,3,0
ble e
fneg 3,0
fsel 2,2,0,3
e:
fadds 1,1,2"""
    b=bytes(ks.asm(a)[0]).hex().upper(); w=[b[k:k+8] for k in range(0,len(b),8)]
    if len(w)%2==0: w.append('60000000')
    w.append('00000000'); return [['C2'+addr,'%08X'%(len(w)//2)]]+[w[k:k+2] for k in range(0,len(w),2)]
for a,l in (('1949C0','lfs 1,0x14(31)'),('1937C8','lfs 1,8(1)'),('194320','lfs 1,0x14(31)')):
    i=[k for k,x in enumerate(out) if x[0]=='C2'+a][0]; n=int(out[i][1],16); out[i:i+n+1]=pin(a,l)
# board overviews: the sky model ends beside the old picture, fill the rest with a colour of that sky (boards = overlays 0x7A..0x7F)
SKY=[0x90D6FF,0xD6D6C4,0x96D7E1,0,0x90D6FF,0x300000]
c="""lis 5,0x802F
lwz 5,0x2F3C(5)
addi 5,5,-0x7A
cmplwi 5,5
bgt d
slwi 5,5,2
bl t
"""+''.join(f'.long {v:#x}\n' for v in SKY)+"""t:
mflr 4
lwzx 4,4,5
rlwinm 3,4,16,24,31
rlwinm 5,4,0,24,31
rlwinm 4,4,24,24,31
b e
d:
li 5,0
e:
"""
b=bytes(ks.asm(c)[0]).hex().upper(); w=[b[k:k+8] for k in range(0,len(b),8)]
if len(w)%2==0: w.append('60000000')
w.append('00000000'); out+=[['C2152BA8','%08X'%(len(w)//2)]]+[w[k:k+2] for k in range(0,len(w),2)]
# menus: the rooms end beside the old picture too. While the menu's module runs, the background is a colour of the room
# 97 shop, 102 party, 103 main hall, 104 solo, 107 free play, 99 deluxe, 100 minigame, 101 control room
for ovl,c in ((97,0x479C7D),(102,0x3090FF),(103,0xF7D39C),(104,0xD6968C),(107,0x003C5A),(99,0x1E80E8),(100,0x1E80E8),(101,0x1E80E8)):
    out+=[['282F2F3E','%08X'%ovl],['022F2EAA','%08X'%(c>>8)],['002F2EAC','%08X'%(c&255)],['E2000001','80008000']]
out.append(['04158C88','C022A180'])   # MBCameraCullCheck: aspect 1.2 -> 2.2, boards kept 4:3 culling
open(sys.argv[1],'w').write('[Video_Settings]\nAspectRatio = 3\n[Gecko]\n$Ultrawide 2.4:1 [gamemasterplc, nSimonFR]\n'+'\n'.join(' '.join(l) for l in out)+'\n[Gecko_Enabled]\n$Ultrawide 2.4:1\n[Gecko_Disabled]\n$16:9 Widescreen\n')
