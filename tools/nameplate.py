# 인물 이름 10개를 이름마다 글자 그림 한 장으로(판 폭: 선택 화면 104 = PE03.SUB, 책갈피 96 = 0.BIN). 글자 번호 0x34~0x3D(원본 소문자 칸, 대본·문구 어디에서도 안 씀)
# 까닭: 시작 자리가 한자 4~5글자 기준으로 코드에 박혀 있고, 찍는 함수는 판 폭을 넘으면 다음 줄로 밀어 써서 글자가 겹침(하스피 12-27)
import sys,struct,functools,numpy as np; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw,ImageFont
import labels,kfont
ID0=0x34; W=95; X=4; TTF='C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf'
NAMES=[k for _,k in labels.L[:10]]
@functools.lru_cache(None)
def glyph(n,px=16,wid=W,Z=8):
    """높이 19, 폭 wid 칸 가운데. 가로만 좁힘"""
    f=ImageFont.truetype(TTF,px*Z); sp=.30*px; adv=lambda c: sp*Z if c==' ' else f.getlength(c)
    nat=sum(adv(c) for c in n); im=Image.new('L',(int(nat)+2*Z,24*Z)); d=ImageDraw.Draw(im); x=Z
    for c in n: d.text((x,16*Z),c,font=f,fill=255,anchor='ls'); x+=adv(c)
    b=im.getbbox(); im=im.crop((b[0],0,b[2],24*Z)); w=min(wid-2,round((b[2]-b[0])/Z))
    a=(np.asarray(im.resize((w,24),Image.BOX)).astype(float)/255)**.6
    lv=np.where(a>.3,np.clip(1+np.rint(a*13),1,14),0).astype(np.uint8); ys=np.where((lv>1).any(1))[0]; lv=lv[ys[0]:ys[-1]+1]; assert lv.shape[0]<=17,(n,lv.shape)
    lv=np.pad(lv,1); ink=lv>1; g=kfont.LUT[np.where(ink,lv,np.where(kfont.dil(ink),1,0)).astype(np.uint8)]
    o=np.zeros((19,wid),np.uint8); y=(19-g.shape[0])//2; x=(wid-g.shape[1])//2; o[y:y+g.shape[0],x:x+g.shape[1]]=g; return o
def table(t):
    """labels.table() 의 앞 10줄 → 글자 하나"""
    return b''.join(bytes([ID0+i,0xFF]).ljust(11,b'\0') for i in range(10))+t[110:]
def _set(b,o,old,new): assert b[o:o+2]==bytes.fromhex(old),(hex(o),b[o:o+2].hex()); b[o:o+2]=bytes.fromhex(new)
def pe03(b):
    b=bytearray(b); D=0x2FC000
    _set(b,0x2FD93E-D,'E104',f'E1{X:02X}'); _set(b,0x2FD946-D,'E60C',f'E6{X:02X}')       # 이름 시작 자리(첫 인물 4, 나머지 12)
    _set(b,0x2FF168-D,'E51E','E51C'); _set(b,0x2FF196-D,'E542','E53F'); return bytes(b)   # 월 30→28, 일 66→63
def exe(b):
    b=bytearray(b); D=0x06004000
    for a in(0x600B378,0x600DAEE,0x600ED4E): _set(b,a-D,'E515','E513')                    # 책갈피 쪽 월 21→19, 일 57→54
    for a in(0x600B36E,0x600DAFC,0x600ED68): _set(b,a-D,'E539','E536')
    return bytes(b)
def font(gl):
    """글자 그림 목록에 이름 10장을 넣음"""
    for i,n in enumerate(NAMES): gl[ID0+i]=glyph(n)
    return gl
