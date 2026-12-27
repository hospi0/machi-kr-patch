# 인물 이름 10개를 이름마다 글자 그림 한 장으로(판 폭: 선택 화면 104 = PE03.SUB, 책갈피 96 = 0.BIN). 글자 번호 = IDS. ★소문자 칸(0x34~)은 «Now Loading...»이 씀 — 한 번 넣었다가 로딩 글이 이름으로 나옴(12-27)
# 까닭: 시작 자리가 한자 4~5글자 기준으로 코드에 박혀 있고, 찍는 함수는 판 폭을 넘으면 다음 줄로 밀어 써서 글자가 겹침(하스피 12-27)
import sys,struct,functools,numpy as np; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw,ImageFont
import labels,kfont
IDS=[0x97,0x98,0x99,0x9A,0x9B,0xC7,3,4,5,6]; DOT=7; MARK=9; NOW=10; W=95; X=4; TTF='C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf'
# 실행 파일이 직접 찍는 칸: ASCII 변환(0x06016080) A-Z a-z 0-9 ! # ( ) 빈칸 그 밖=1, 구석 표시 0xD9, 문구 KEEP, 범인 입력 단추
SYS={1,2,8,0xB,0xF,0x4E,0x4F,0xD9,0xC5,0xC6,0xD0,0xD1,0xD2,*labels.KEEP.values(),*range(0x10,0x4E)}
assert not (SYS|set(labels.FREE))&{*IDS,DOT,MARK,NOW} and len({*IDS,DOT,MARK,NOW})==13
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
def tight(w):
    """본문과 같은 글자를 테두리 1점씩 겹쳐 붙인 한 장(획은 그대로)"""
    o=None
    for c in w:
        g=kfont.glyph(c,19)[0]
        if o is None: o=g.copy(); continue
        n=np.zeros((19,o.shape[1]+g.shape[1]-1),np.uint8); n[:,:o.shape[1]]=o; v=n[:,o.shape[1]-1:]; np.maximum(v,g,out=v); o=n
    return o
def table(t):
    """labels.table() 의 앞 10줄 → 글자 하나"""
    return b''.join(bytes([IDS[i],0xFF]).ljust(11,b'\0') for i in range(10))+t[110:264]+bytes([NOW,0xFF]).ljust(11,b'\0')+bytes([MARK,0xFF]).ljust(11,b'\0')+t[286:]      # 25 = «책갈피»(뒤에 번호)
def _set(b,o,old,new): assert b[o:o+2]==bytes.fromhex(old),(hex(o),b[o:o+2].hex()); b[o:o+2]=bytes.fromhex(new)
def pe03(b):
    b=bytearray(b); D=0x2FC000
    _set(b,0x2FD93E-D,'E104',f'E1{X:02X}'); _set(b,0x2FD946-D,'E60C',f'E6{X:02X}')       # 이름 시작 자리(첫 인물 4, 나머지 12)
    _set(b,0x2FF168-D,'E51E','E51C'); _set(b,0x2FF196-D,'E542','E53F'); return bytes(b)   # 월 30→28, 일 66→63
def exe(b):
    b=bytearray(b); D=0x06004000
    for a in(0x600B378,0x600DAEE,0x600ED4E): _set(b,a-D,'E515','E513')                    # 책갈피 쪽 월 21→19, 일 57→54
    for a in(0x600B36E,0x600DAFC,0x600ED68): _set(b,a-D,'E539','E536')
    for y,x in((0x600B47C,0x600B482),(0x600BAB8,0x600BABE),(0x600D370,0x600D372),(0x600D5B0,0x600D5B2),(0x600DA62,0x600DA64)): _set(b,y-D,'E606','E603'); _set(b,x-D,'E505','E50D')      # «현재 시각»(24번): 이름(y 3)보다 3점 낮고 붙어 있던 것 → 같은 높이, x 5→13(오른쪽 끝은 그대로, 12-27 제보 9)
    _set(b,0x6016116-D,'00DD',f'00{DOT:02X}')      # 영문 문구의 마침표: 0xDD 는 본문 한글이 차지함(«...»이 «해해해»)
    _set(b,0x600D986-D,'E506','E505'); _set(b,0x600D994-D,'E52F','E533')      # 책갈피 글 6→5, 번호 47→51(글이 38→45점이라 겹쳤음, 12-27 제보)
    _set(b,0x6015DF6-D,'84D4','84DA')      # 줄 접는 한도 291→303: 원본은 부호(번호 16 이하)만 291 뒤에 매달리는데 한글판 부호는 번호가 커서 마침표 하나가 다음 줄로 밀림(12-27 제보 8)
    b[0x600F500-D:0x600F698-D]=pageend(bytes(b[0x600F500-D:0x600F698-D]))
    b[0x6015EEC-D:0x6015F3C-D]=newline(bytes(b[0x6015EEC-D:0x6015F3C-D]))
    return bytes(b)
def pageend(old):
    """«다음 글자까지 줄바꿈이 몇 번» 0x0600F500: 쪽 끝 {20} 을 만나면 1 을 돌려줌.
    원본은 쪽 끝도 지나쳐서, 글자 줄넘김(0x06015C68)이 «다음 쪽 첫 글자»가 이 줄에 안 들어간다고 줄을 넘김 → 9번째 줄이면 화면이 지워지고 쪽 넘김 그림만 남음(12-27 제보 11, 한글판 133쪽·원본 0쪽)"""
    A=0x600F500; b=bytearray(old)
    def s(a,o,n): o,n=[bytes.fromhex(x) for x in(o,n)]; assert len(o)==len(n) and b[a-A:a-A+len(o)]==o,(hex(a),b[a-A:a-A+len(o)].hex()); b[a-A:a-A+len(o)]=n
    s(0x600F578,'01BC 621C','00BC 620C')                       # 명령 번호를 r0 에
    s(0x600F586,'A087 0009','A016 8820')                       # 표 밖 명령 → 아래 토막, r0 == 0x20 ?
    s(0x600F598,'0022','0024')                                 # 08 명령 처리 시작 한 칸 뒤로
    s(0x600F5B2,'61C3 7101 A075 6C1C','A077 7C01 8B6F A07E')   # 14: 줄 +1 / 토막: 20 이 아니면 0600F698, 맞으면 0600F6B8 로
    s(0x600F5BA,'6193 31DC 6013 04BC D22F 012C 644C 4418 611C 241B 344C 9149 D02C A063 341C',
                'EC01 6193 31DC 31BC 6414 6110 644C 4418 611C 241B 344C 9149 D02C A063 341C')      # (1 을 돌려줌) / 08: 하는 일 같음
    return bytes(b)
def newline(old):
    """줄바꿈 함수 0x06015EEC 를 제자리에서 다시 씀: 하는 일은 같고 «앞 줄 글자 끝»(84C8)을 84CE 에도 적음.
    두 줄에 걸친 팁 낱말의 첫 줄 밑줄은 84CE 까지 긋는데, 원본은 자동 줄넘김 때만 적어서 우리가 넣은 줄바꿈에서는 옛 값(보통 302)이 남음(12-27 제보)"""
    assert old[:8]==bytes.fromhex('2FE64F22D20CD10D') and old[56:80].hex()=='060d84d8060d84d0060d84c4060d84c6060d84d206015e98'
    c=('2FE6 4F22 6EF3 D30C'          # r3 = 060D84C0
       ' 8534 8137'                   # 84C8 → 84CE
       ' 8538 813C'                   # 왼쪽(84D0) → x(84D8)
       ' 8436 610C 8532 7005 301C 8132 620D'   # y(84C4) += 5 + 줄 높이(84C6)
       ' 8539 610D 3216 8B02'         # 아래끝(84D2)을 넘으면
       ' D105 410B 0009'              # 화면 지움 06015E98
       ' 6FE3 4F26 000B 6EF6')
    c=bytes.fromhex(c.replace(' ','')); assert len(c)==52
    r=c+b'\0\x09'*2+bytes.fromhex('060D84C006015E98'); return r+b'\0\x09'*((80-len(r))//2)
def font(gl,org):
    """글자 그림 목록에 이름 10장과 원본 마침표를 넣음. org = 원본 글꼴 그림"""
    for i,n in zip(IDS,NAMES): gl[i]=glyph(n)
    gl[DOT]=org[0xDD]; gl[MARK]=tight('책갈피'); gl[NOW]=tight('현재 시각')      # 번호와 아랫줄 맞춤
    for i in SYS: assert gl[i].shape==org[i].shape and (gl[i]==org[i]).all(),('실행 파일이 쓰는 칸이 바뀜',hex(i))
    return gl
