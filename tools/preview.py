# 미리보기: 원본 스샷(왼쪽)과 같은 자리에 한글을 얹은 그림(오른쪽). 바탕은 단색
import sys,json; sys.path.insert(0,'tools'); import check,put
from PIL import Image,ImageDraw,ImageFont
S=5.5; OX=5
def base(n):
    return Image.new('RGB',(1760,1307),(96,104,112))
def draw(im,k,left=16,top=20,hs=(),col='white'):
    d=ImageDraw.Draw(im); y=top; tip=False
    for l in check.lines(k,left,hs):
        x=left; h=max([h for _,h in l] or [19])
        for c,hh in l:
            z=check.size(hh); f=ImageFont.truetype(check.fnt(16).path,int(z*S)); yy=y+(h-hh)
            d.text(((x+OX)*S,yy*S-6),c,font=f,fill=col,stroke_width=7,stroke_fill=(16,16,16)); x+=check.adv(c,hh)
        y+=check.step(h)
    return y
K=put.rd('data/ko/1U1.tsv'); R=put.rd('data/ko/1R1.tsv'); B=check.BIG
def pair(n,f):
    o=Image.open(f'work/states/{n}.png').convert('RGB'); b=base(n) if n!=7 else Image.new('RGB',o.size); f(b)
    w=Image.new('RGB',(3540,1307),'gray'); w.paste(o,(0,0)); w.paste(b,(1780,0)); return w.resize((1770,654),Image.LANCZOS)
def c15(b):
    d=ImageDraw.Draw(b); y=20
    for t,k,c in(('A',R['83'],(255,120,180)),('B',R['6'],'white')):
        draw(b,t,30,y,(),c); y=draw(b,k,54,y,(),c)
L=[pair(8,lambda b:draw(b,K['3'])),pair(12,lambda b:draw(b,'/'.join(K['5'].split('/')[:2]),16,20,B['1U1.5'])),pair(15,c15)]
w=Image.new('RGB',(1770,654*len(L)+10*(len(L)-1)),'gray'); [w.paste(i,(0,q*664)) for q,i in enumerate(L)]; w.save('미리보기/한글_배치_비교.png')
