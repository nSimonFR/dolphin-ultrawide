# gen.py <out.ini> [S]: build GP6P01r0.ini from gamemasterplc's 16:9 (16x9.txt, S = 4/3) and 21:9 (21x9.txt, S = 1.75) codes
# S = picture width / 4:3 width: 1.8 is 2.4:1. Where the two codes differ, the value is carried on in a straight line to S
import os,struct,sys
S=float(sys.argv[2]) if len(sys.argv)>2 else 1.8
D=os.path.dirname(os.path.abspath(__file__))
A,B=[[l.split() for l in open(os.path.join(D,n))] for n in ('16x9.txt','21x9.txt')]
assert len(A)==len(B)
F=lambda h:struct.unpack('>f',bytes.fromhex(h))[0]
H=lambda v:struct.pack('>f',v).hex().upper()
t=(S-4/3)/(1.75-4/3)
mix=lambda a,b:1/S if abs(a-.75)<1e-3 else a+t*(b-a)          # 0.75 is 1/S, not on a line
out=[]
for a,b in zip(A,B):
    if a==b: out.append(a); continue
    if a[0]==b[0] and a[0][:2] in ('04','08'): out.append([a[0],H(mix(F(a[1]),F(b[1])))]); continue
    if a[1][:4]=='61CE':                                       # lis r14 + ori r14: a full float
        v=H(mix(F(a[0][4:]+a[1][4:]),F(b[0][4:]+b[1][4:]))); out.append([a[0][:4]+v[:4],'61CE'+v[4:]]); continue
    n=[]
    for x,y in zip(a,b):                                       # lis: the upper half of a float
        if x==y: n.append(x); continue
        assert x[:2] in ('3C','3D')
        v=1/(S-1) if x=='3C804040' else mix(F(x[4:]+'0000'),F(y[4:]+'0000'))
        n.append(x[:4]+H(v)[:4])
    out.append(n)
# scenery that ends beside the old picture: while that module runs, the background gets the colour next to it
# 30 = Sink or Swim (was bright green)
for ovl,c in ((30,0x1943FF),):
    out+=[['282DDB36','%08X'%ovl],['022DDAA2','%08X'%(c>>8)],['002DDAA4','%08X'%(c&255)],['E2000001','80008000']]
open(sys.argv[1],'w').write('[Video_Settings]\nAspectRatio = 3\n[Gecko]\n$Ultrawide 2.4:1 [gamemasterplc, nSimonFR]\n'+'\n'.join(' '.join(l) for l in out)+'\n[Gecko_Enabled]\n$Ultrawide 2.4:1\n[Gecko_Disabled]\n$16:9 Widescreen\n')
