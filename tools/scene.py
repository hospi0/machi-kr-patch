# 한 쪽을 게임 글꼴·줄 규칙으로 원래 배경에 그림: python tools/scene.py <스테이트> <대본> <쪽> <이름>
import sys; sys.path.insert(0,'tools'); import kfont,check,put,gsf,bg,numpy as np
from PIL import Image
n,f,p,nm=sys.argv[1:5]; k=put.rd(f'data/ko/{f}.tsv')[p]
fl=[]; t=False
for c in k:
    if c in '[]': t=c=='['
    elif c not in '/|@<>_': fl.append((c,t))
cs=sorted({c for c,_ in fl}); G=[kfont.glyph(c) for c in cs]; print('잘린 획',[(c,g[1]) for c,g in zip(cs,G) if g[1]])
open('work/test.gsf','wb').write(kfont.gsf_bytes([g[0] for g in G])); D=gsf.load('work/test.gsf')
assert all((d[0],d[1],d[2])==(g[0].shape[1],g[0].shape[0],g[0].tobytes()) for d,g in zip(D,G))
im=bg.rgb(bg.layer(n,0)).copy()[:,:320]; q=0; y=18   # 화면 실측(스테이트 8)
for l in check.lines(k):
    x=16
    for c,h in l:
        while fl[q][0]!=c: q+=1
        g=np.frombuffer(D[cs.index(c)][2],np.uint8).reshape(h,-1); col=(140,255,150) if fl[q][1] else (255,)*3; q+=1
        for yy,xx in zip(*np.where(g)): im[y+yy,x+xx]=[int(16+(v-16)*(int(g[yy,xx])-1)/13) for v in col]
        x+=g.shape[1]+1
    y+=21
o=Image.open(f'work/states/{n}.png').convert('RGB'); w=Image.new('RGB',(1760,1307)); w.paste(Image.fromarray(im).resize((1706,1307),0),(27,0))
w.save(f'미리보기/{nm}_한글.png'); c=Image.new('RGB',(3540,1307),'gray'); c.paste(o,(0,0)); c.paste(w,(1780,0)); c.save(f'미리보기/{nm}_비교.png')
