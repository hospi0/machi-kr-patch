# 대본 → 원문 텍스트(work/jp/<장><이름>.txt). 명령은 {번호:인자}, 문맥으로 가나 크기·모양 보정
import sys,json,re,glob,os; sys.path.insert(0,'tools'); import snb
C=json.load(open('data/charmap.json',encoding='utf-8')); os.makedirs('work/jp',exist_ok=True)
h2k=lambda s:''.join(chr(ord(c)+0x60) if 'ぁ'<=c<='ゖ' else c for c in s); k2h=lambda s:''.join(chr(ord(c)-0x60) if 'ァ'<=c<='ヶ' else c for c in s)
def fix(s):
    s=re.sub('[冖亠―−](?=[ァ-ヶぁ-ん！？。、…」])','ー',s)
    s=re.sub('(?<=[ァ-ヶ])[へべぺ](?=[ァ-ヶー])',lambda m:h2k(m[0]),s); s=re.sub('(?<=[ぁ-ん])[ヘベペ](?=[ぁ-ん])',lambda m:k2h(m[0]),s)
    return s
def main(d,p):
    nm=os.path.basename(p)[:-4]; f=C.get(f'{d}{nm}') or C[f'{d}'+('Z' if nm=='MENU' else nm[0])]; b=open(p,'rb').read(); out=[]; t=''
    for o,k,a in snb.parse(b)[0]:
        if k=='t': t+=f[a]
        else:
            if t: out.append(fix(t)); t=''
            if k=='nop': out.append('{n}')
            elif k=='end': out.append('{END}')
            else: out.append('{%02X%s}'%(k[1],':'+a.hex() if a else '')); 
            if isinstance(k,tuple) and k[1] in(0x14,0x1b): out.append('\n' if k[1]==0x14 else '')
    if t: out.append(fix(t))
    open(f'work/jp/{d}{nm}.txt','w',encoding='utf-8').write(''.join(out))
for d in(1,2):
    for p in sorted(glob.glob(f'work/orig{d}/*.SNB')): main(d,p)
