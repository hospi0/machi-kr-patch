# 한글 글자 → GSF 글자(폭,높이,4비트: 0 투명 1 테두리 ~ E 흰색). 폭+1 = check.adv 와 같게
import sys,functools,numpy as np; sys.path.insert(0,'tools'); import check
from PIL import Image,ImageDraw
LIM={19:16}      # 게임이 팁 낱말 색을 위 16줄까지만 입힘(실기 12-26) — 원본 본문 글자도 16줄 안
LUT=np.array([0,1,1,3,4,5,6,7,8,9,10,12,14,14,14,15],np.uint8)   # 거의 흰 단계는 흰색으로(압축 이득)
ROT={'﹁':'「','﹂':'」','⋮':'…'}      # 세로쓰기 부호 = 가로 부호를 오른쪽으로 90도
def dil(m):
    p=np.pad(m,1); r=np.zeros_like(m)
    for dy in(0,1,2):
        for dx in(0,1,2): r|=p[dy:dy+m.shape[0],dx:dx+m.shape[1]]
    return r
@functools.lru_cache(None)
def art(c,h):
    """테두리까지 붙인 그림(잉크+사방 1점)과 칸 안 세로 위치"""
    if c in ROT:
        a=np.rot90(art(ROT[c],h)[0],-1); return a[:LIM.get(h,h)],max(0,(LIM.get(h,h)-a.shape[0])//2)
    f=check.fnt(check.size(h)); M=24; W=round(f.getlength(c)); im=Image.new('L',(W+2*M,h+2*M)); base=round(h*14/19)
    ImageDraw.Draw(im).text((M,M+base),c,font=f,fill=255,anchor='ls'); a=(np.asarray(im).astype(float)/255)**.6
    lv=np.where(a>.3,np.clip(1+np.rint(a*13),1,14),0).astype(np.uint8); ink=lv>1
    lim=LIM.get(h,h)-2                      # 잉크가 쓸 수 있는 줄 수(테두리 2줄 뺌)
    ys=np.where(ink.any(1))[0]; lv=lv[ys.min()-1:ys.max()+2]; top=ys.min()-1; n=ys.max()-ys.min()+1; cutn=0
    while n>lim:                            # 이웃과 가장 비슷한 줄 하나를 빼서 높이만 줄임(굵기·폭 그대로)
        d=[(int(abs(lv[r].astype(int)-lv[r+1]).sum()),-abs(r-n*0.6),r) for r in range(2,n)]; r=min(d)[2]; lv=np.delete(lv,r,0); n-=1; cutn+=1
    ink=lv>1; ys,xs=np.where(ink); full=np.where(ink,lv,np.where(dil(ink),1,0)).astype(np.uint8)
    full=LUT[full]
    y0,y1,x0,x1=ys.min()-1,ys.max()+2,xs.min()-1,xs.max()+2
    return full[y0:y1,x0:x1],y0+top-M
def width(c,h): return art(c,h)[0].shape[1]
@functools.lru_cache(None)
def glyph(c,h=19):
    w=check.adv(c,h)-1; g=np.zeros((h,w),np.uint8)
    if c in ' 　': return g,0
    a,y=art(c,h); H,W=a.shape
    y=max(0,min(y,LIM.get(h,h)-H)); x=(w-W)//2; lost=0 if H<=h and W<=w else 1      # 테두리까지 한 점도 안 잘려야 함
    if not lost: g[y:y+H,x:x+W]=a
    return g,lost
def pack(g):
    v=g.flatten().tolist(); n=[]; i=0
    while i<len(v):
        j=i
        while j<len(v) and v[j]==v[i] and j-i<19: j+=1
        if j-i>=4: n+=[15,v[i],j-i-4]; i=j
        else: n.append(v[i]); i+=1
    if len(n)&1: n.append(0)
    b=bytes([g.shape[1],g.shape[0]])+bytes(n[q]<<4|n[q+1] for q in range(0,len(n),2))
    return b+bytes(-len(b)%4)
def gsf_bytes(gl):
    import struct
    n=len(gl)+(len(gl)&1); d=[pack(g) for g in gl]; d+=[d[-1]]*(n-len(gl)); o=n*2; t=[]; b=b''
    o+=-o%4; pad=o-n*2
    for x in d: t.append((o+len(b))//4); b+=x
    return struct.pack('>%dH'%n,*t)+bytes(pad)+b
