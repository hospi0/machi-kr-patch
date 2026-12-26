# 스테이트마다 적재된 대본·글꼴과 현재 읽는 위치 → 그 둘레 글을 게임 글꼴로 그림
import sys,struct,glob,os; sys.path.insert(0,'tools'); import snb,gsf,numpy as np
from PIL import Image
F={}
for i in sys.argv[1:]:
    tip=i.endswith("t"); i=i.rstrip("t")
    H=open(f'work/mem/{i}/WorkRAMH.bin','rb').read(); L=open(f'work/mem/{i}/WorkRAML.bin','rb').read()
    S=H[0x9e710:]; best=[]
    for p in glob.glob('work/orig[12]/*.SNB'):
        b=open(p,'rb').read(); m=sum(1 for o in range(0,min(len(b),len(S)),256) if b[o:o+256]==S[o:o+256]); best.append((m/((min(len(b),len(S))+255)//256),p))
    G=[p for p in glob.glob('work/orig[12]/*.GSF') if L[0xC0000:0xC0000+400]==open(p,'rb').read()[:400]]
    best.sort(reverse=True); ptr=[struct.unpack_from('>I',H,a)[0] for a in(0xB8134,0xB8138)]
    f0=struct.unpack_from('>I',H,0x46DD8)[0]
    print(i,'대본',[(round(a,2),p[-13:]) for a,p in best[:2]],'글꼴',G[:2],'글꼴포인터',hex(f0),'위치',[hex(x) for x in ptr])
    b=open(best[0][1],'rb').read(); r,_=snb.parse(b)
    if not G: continue
    fn=gsf.load(G[0]); P=ptr[1] if tip else ptr[0]
    k=min(range(len(r)),key=lambda j:abs(r[j][0]-P)); im=Image.new('L',(900,330),40); x=y=4; row=[]
    for q in r[max(0,k-150):k+60]:
        if q[1]=='t':
            if q[2]>=len(fn): continue
            g=fn[q[2]]; im.paste(Image.fromarray(np.frombuffer(g[2],np.uint8).reshape(g[1],g[0])*17),(x,y)); x+=g[0]+1
        elif isinstance(q[1],tuple) and q[1][1] in(0x1b,0x14): 
            if x>4 and q[1][1]==0x1b: x=4; y+=24
        if x>860: x=4; y+=24
    im.save(f'work/where_{i}.png')
