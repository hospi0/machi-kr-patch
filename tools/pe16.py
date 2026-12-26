# 범인 이름 입력(PE16.SUB): 글자판 65칸·정답·결과 번호를 한글로. 글꼴 번호는 2K5 의 *.map.json
import struct,json,sys; sys.path.insert(0,'tools')
KEY=[c for l in open('data/keyboard.tsv',encoding='utf8') if l[0]!='#' for c in l.split()]; assert len(KEY)==65==len(set(KEY)) and KEY[49:51]==['←','↵']
CHARS=[c for c in KEY if c not in '←↵']            # 폭 재는 함수가 한 바이트 번호만 바르게 읽으므로 반드시 240 미만
ANS=[(l.rstrip('\n').split('\t')+[''])[:3] for l in open('data/culprit.tsv',encoding='utf8') if l[0]!='#']; assert len(ANS)==59
def patch(b,mp):
    I={c:i for c,h,i in mp if h==19}; I|={'←':0xD0,'↵':0xD2}; J=json.load(open('data/charmap.json',encoding='utf-8'))['2K5']; b=bytearray(b)
    assert all(I[c]<0xF0 and I[c] not in(0x4E,0xC5,0xC6,0xD0,0xD1,0xD2) for c in CHARS)
    num=b[0x838:0x838+59]; assert b[0x838+59]==0xFF
    for i,(j,k,x) in enumerate(ANS):
        r=struct.unpack_from('>16H',b,0xD8+i*32); assert ''.join(J[c] for c in r[:r.index(0xFFFF)])==j,(i,j)
    struct.pack_into('>66H',b,0,*[I[c] for c in KEY],0xFFFF); struct.pack_into('>42H',b,0x84,*[0xFFFF]*42)
    A=[(k,n) for (j,k,x),n in zip(ANS,num) if x!='뺌']; assert len({k for k,_ in A})==len(A) and all(set(k)<=set(CHARS) and len(k)<=13 for k,_ in A)
    b[0xD8:0x838]=b'\xff'*(59*32); b[0x838:0x838+60]=b'\xff'*60
    for i,(k,n) in enumerate(A): struct.pack_into(f'>{len(k)}H',b,0xD8+i*32,*[I[c] for c in k]); b[0x838+i]=n
    print('이름 입력: 글자',len(CHARS),'정답',len(A),'결과 번호 종류',len({n for _,n in A}),'/',len(set(num)),'빠진 번호',sorted(set(num)-{n for _,n in A})); return bytes(b)
