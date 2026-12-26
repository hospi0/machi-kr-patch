# 한국어 줄의 화면 배치·이름 검사 (put.py 가 부름)
import re,sys,json,functools; sys.path.insert(0,'tools')
from PIL import ImageFont
SZ=16; F=ImageFont.truetype('C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf',SZ)
L,R,CL,MAXL=16,302,54,9
fnt=functools.lru_cache(None)(lambda s:ImageFont.truetype('C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf',s))
BIG=json.load(open('data/big.json'))
def size(h): return SZ if h==19 else 13 if h==17 else max(9,round(h*20/23))   # 원본 글자 높이 → 한글 글꼴 크기
@functools.lru_cache(None)
def adv(c,h=19):
    s=size(h)
    if c==' ': return round(s*.38)
    if c=='　': return 15 if h==17 else s
    import kfont
    if h==17 and '가'<=c<='힣' and kfont.width(c,h)<=14: return 15     # 케이마 암호문 바둑판: 칸 고정(세로 줄이 맞아야 읽힘)
    return max(round(fnt(s).getlength(c)),kfont.width(c,h))+1      # 칸 = 테두리까지 담는 폭
def step(h): return 21 if h<=19 else h+4
def wrap(cs,left=L):
    """[(글자,높이)] → 줄 목록(낱말 단위로 접음). 부호로 붙은 긴 덩어리는 부호 뒤에서도 접음"""
    parts=[]; cur=[]
    for q,(c,h) in enumerate(cs):
        if cur and ((c in ' 　' and cur[-1][0] not in ' 　') or (cur[-1][0] in '.,!?…」』”)' and c not in ' 　.,!?…」』”)')): parts.append(cur); cur=[]
        cur.append((c,h if c!='　' else 19))
    if cur: parts.append(cur)
    out=[[]]; x=left
    for a in parts:
        n=sum(adv(*g) for g in a); vis=n
        if x+vis>R and out[-1]:
            out.append([]); x=left
            while a and a[0][0]==' ': a=a[1:]
            n=sum(adv(*g) for g in a)
        if left+n>R:
            for g in a:
                if x+adv(*g)>R: out.append([]); x=left
                out[-1].append(g); x+=adv(*g)
        else: out[-1]+=a; x+=n
    return out
def lines(k,left=L,hs=()):
    hs=list(hs); h=19; r=[]; cur=[]
    for c in k:
        if c=='<': h=hs.pop(0) if hs else 23
        elif c=='>': h=19
        elif c in '/_': r+=wrap(cur,left); cur=[]
        elif c not in '@[]|': cur.append((c,h if c!='　' else 19))
    r+=wrap(cur,left)
    while r and not r[-1]: r.pop()
    for q in range(len(r)-1,0,-1):   # 아래쪽 배치용 빈 줄이 남으면 줄임
        if over(r) and not r[q] and not r[q-1]: del r[q]
    return r
def over(r):
    r=list(r)
    while r and all(c in ' 　' for c,_ in r[-1]): r.pop()   # 끝의 빈칸 줄은 화면에 안 보임
    return 20+sum(step(max([h for _,h in l] or [19])) for l in r[:-1])>198
def split(k,cut=0,hs=()):
    """한 쪽을 넘으면 '/'(버튼 대기)나 문장 끝 '|' 에서 쪽 나눔. cut 앞(선택지 글)은 나누지 않음. 불가능하면 None"""
    if not over(lines(k,L,hs)): return [k]
    best=None
    for q,c in enumerate(k):
        if not(c=='/' or c=='|' and k[q-1:q] in ('.','!','?')) or q<cut or k[:q].count('<')!=k[:q].count('>') or k[:q].count('[')>k[:q].count(']'): continue
        n=k[:q].count('<'); A,B=lines(k[:q],L,hs[:n]),lines(k[q+1:],L,hs[n:])
        if not over(A) and len(A)>1:
            v=(over(B),c!='/',abs(len(A)-len(B)) if not over(B) else -len(A))
            if best is None or v<best[0]: best=(v,q,n)
    if best is None:      # 나눌 표시가 없는 긴 한 덩어리: 문장 끝·→·쉼표·가운뎃점 뒤에서(글자는 앞쪽에 남김)
        for cs in ('.!?','→',',·…'):
            for q,c in enumerate(k):
                if c not in cs or q<cut or k[q+1:q+2] in tuple('.,!?…」』”)') or k[:q+1].count('<')!=k[:q+1].count('>') or k[:q+1].count('[')>k[:q+1].count(']'): continue
                n=k[:q+1].count('<'); A,B=lines(k[:q+1],L,hs[:n]),lines(k[q+1:],L,hs[n:])
                if over(A) or len(A)<2: continue
                v=(over(B),abs(len(A)-len(B)) if not over(B) else -len(A))
                if best is None or v<best[0]: best=(v,q,n)
            if best: break
        if best is None: return None
        _,q,n=best; r=split(k[q+1:].lstrip(' '),0,hs[n:])
        return None if r is None else [k[:q+1]]+r
    _,q,n=best; r=split(k[q+1:],0,hs[n:])
    return None if r is None else [k[:q]]+r
NM=[l.rstrip('\n').split('\t') for l in open('data/names.tsv',encoding='utf-8') if '\t' in l and l[0]!='#']
NM.sort(key=lambda x:-len(x[0]))  # 긴 이름 먼저(末永く ⊃ 末永)
CH=json.load(open('data/choice.json',encoding='utf-8'))
def names(j,k):
    j=re.sub(r'[@|_\[\]<>]','',j); k=re.sub(r'[@|_\[\]<>]','',k); e=[]
    for a,b in NM:
        if a in j:
            if not any(x in k for x in b.split(',')): e.append(f'이름 {a}={b}')
            j=j.replace(a,'\x00')
    return e
EX={'1K3.55','1K3.57','1M1.382','2M5.260','2M5.263','2Y4.276'}   # 이름을 일부러 뺀 쪽(선택지 폭·장기 말 桂馬)
def check(f,i,j,k):
    e=[] if f'{f}.{i}' in EX else names(j,k); c=CH.get(f+'.'+i); cut=0
    if c is not None:
        c,mx=c
        h=k; seen=0; cut=len(k)      # 선택지 = {12} 앞까지, 표시 개수로 자름
        for q,ch in enumerate(k):
            if ch in '@/|_[]': 
                seen+=1
                if seen>c: cut=q; break
        m=len(lines(k[:cut],CL,BIG.get(f+'.'+i,())))
        if m>mx: e.append(f'선택지 {m}줄(원문 {mx}줄)')
    n=len(lines(k,L,BIG.get(f+'.'+i,())))
    if n>9 and n<=len(re.split('[_/]',j))+1: pass  # 원문부터 화면보다 긴 연출 쪽(2M5.246)
    elif split(k,cut,BIG.get(f+'.'+i,[])) is None: e.append(f'{len(lines(k,L,BIG.get(f+"."+i,())))}줄이고 나눌 자리 없음')
    return e
