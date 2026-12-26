# 문장부호 뒤 띄어쓰기 넣기(이 프로젝트 예외, 하스피 12-26). fix(k) 는 여러 번 돌려도 같음
import re
MK='@|<>[]'
def fix(k):
    out=''; n=len(k)
    for i,c in enumerate(k):
        if c not in ' 　/_'+MK and out:
            q=len(out)                      # 앞의 표시를 건너 바로 앞 글자
            while q and out[q-1] in MK: q-=1
            p=out[q-1] if q else ''
            if p and p in '.,!?…' and c not in '.,!?…」』”’)）>~♥/_　':
                m=re.search(r'([.,!?…]+)$',out[:q]).group(1); b=out[:q-len(m)].rstrip(MK); pv=b[-1:] 
                ok=not((set(m)<={'…'}) and (pv=='' or pv in '「『“‘(（/_ 　.,!?'))       # 문장 첫머리 줄임표는 붙임
                if c.isdigit() and m in('.',',') and (pv.isdigit() or b.endswith('No')): ok=False
                if m=='.' and c.isascii() and c.isalpha() and pv.isascii() and pv.isalpha(): ok=False
                if ok:
                    tail=out[q:]; s=len(tail)       # 빈칸은 표시 뒤(색 바뀜·크기 바뀜 앞)에
                    while s and tail[s-1] in '[<': s-=1
                    out=out[:q]+tail[:s]+' '+tail[s:]
        out+=c
    out=re.sub(r'([」』][@|<>\]]*)(?=[「『])',lambda m:m.group(1)+' ',out)          # 닫는 부호 다음 새 대사
    out=re.sub(r'(」\|)(?=그 \d|막무가내|제\d)',r'\1 ',out)
    return re.sub(r'([.!?]@*\|@*)(?=…)',r'\1 ',out)                       # 새 문장 첫머리 줄임표
if __name__=='__main__':
    for s in ('「네.네,저,저기……|알겠어요」','「……그래.|그럼,[보도]는 No.1,000원!?뭐……@하지만」/끝.@_다음','「@………@」/「?!……」/A.B 오전 11.5'): print(fix(s), fix(fix(s))==fix(s))
