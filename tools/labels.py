# 0.BIN 고정 문구 + 모든 글꼴이 함께 쓰는 한 바이트 번호 배정
import json
BASE=0x060285A0; ROWS=28; KEEP={**{'／':0x7C,'：':0x7D,'×':0xDC}}
# 게임 코드·PE16(글자판)이 직접 쓰지 않는 원본 가나·한자 칸(0x97~9B·C5~C7·D0~D2·D9·DC 는 비켜 감)
FREE=[*range(0x50,0x7C),*range(0x7E,0x97),*range(0x9C,0xC5),*range(0xC8,0xD0),*range(0xD3,0xD9),0xDA,0xDB,*range(0xDD,0xF0)]
L=[l.rstrip('\n').split('\t') for l in open('data/labels.tsv',encoding='utf8') if l[0]!='#']
assert len(L)==ROWS and all(len(k)<=10 for _,k in L)
CH=sorted({c for _,k in L for c in k if c not in KEEP}); FIXED={c:FREE[i] for i,c in enumerate(CH)}      # 모든 장 글꼴 공통 칸(본문 높이 19)
REST=[i for i in FREE if i not in FIXED.values()]
def table(): return b''.join(bytes([KEEP.get(c) or FIXED[c] for c in k]+[0xFF]).ljust(11,b'\0') for _,k in L)
def patch(b):
    o=BASE-0x06004000; J=json.load(open('data/charmap.json',encoding='utf-8'))['2K5']
    for i,(j,_) in enumerate(L):
        s=b[o+i*11:o+i*11+11]; assert ''.join(J[x] for x in s[:s.index(255)])==j,(i,j)     # 원본 문구 자리 확인
    t=table(); assert len(t)==308; return b[:o]+t+b[o+308:]
if __name__=='__main__': b=open('work/orig1/0.BIN','rb').read(); print(len(FREE),len(FIXED),len(REST),len(patch(b))==len(b),''.join(CH))
