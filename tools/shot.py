# 만든 SNB·GSF 를 그대로 읽어 화면 그림: python tools/shot.py <대본> <첫 글> <바탕 스테이트|0> <저장 이름>
import sys; sys.path.insert(0,'tools'); import asm,gsf,json,bg,numpy as np
from PIL import Image
n,q,st,nm=sys.argv[1:5]; F=gsf.load('work/out/U.GSF'); I={int(k):v for k,v in json.load(open('work/out/U.ids.json',encoding='utf-8')).items()}
_,t,_=asm.load(open(f'work/out/{n}.SNB','rb').read()); tx=''; ix=[]
for i,k in enumerate(t):
    if k[0]=='t': tx+=I.get(k[1],'?'); ix.append(i)
i=ix[tx.index(q)]
while not(isinstance(t[i][0],tuple) and t[i][0][1]==0x20): i-=1
im=bg.rgb(bg.layer(st,0)).copy()[:,:320] if st!='0' else np.zeros((224,320,3),np.uint8)
x=16; y=20; H=19; tip=0; i+=1
while not(isinstance(t[i][0],tuple) and t[i][0][1] in(0x20,8)):
    k=t[i]; i+=1
    if k[0]=='t':
        w,h,d=F[k[1]][:3]; H=max(H,h); g=np.frombuffer(d,'u1').reshape(h,w); c=(60,140,255) if tip else (255,)*3
        for a,b in zip(*np.where(g)):
            if y-2+a<224 and x+b<320: im[y-2+a,x+b]=[int(16+(v-16)*(int(g[a,b])-1)/13) for v in c]
        x+=w+1
    elif isinstance(k[0],tuple):
        m=k[0][1]; v=int.from_bytes(k[1],'big')
        if m==0x14: x=16; y+=H+4 if H>19 else 21; H=19
        elif m==0x1E: x=v
        elif m==0x1F: y=v
        elif m==5: tip=1
        elif m==6: tip=0
w=Image.new('RGB',(1760,1307)); w.paste(Image.fromarray(im).resize((1706,1307),0),(27,0)); w.save(f'미리보기/{nm}.png')
