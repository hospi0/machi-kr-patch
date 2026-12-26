# 실행 파일 안 고정 글꼴 번호 문자열 찾기
import json,struct,sys
C=json.load(open('data/charmap.json',encoding='utf-8'))['2K5']; I={}
for i,c in enumerate(C[:300]): I.setdefault(c,i)
b=open('work/orig2/0.BIN','rb').read(); B=0x06004000
def enc(s,m):
    v=[I[c] for c in s]
    return bytes(v) if m==1 else struct.pack('>%dH'%len(v),*v) if m==2 else struct.pack('>%dL'%len(v),*v)
if __name__=='__main__':
    print('あ=',I['あ'],'ん=',I['ん'],'ぁ=',I['ぁ'],'゛',I['゛'])
    for s in('ぬまた','たけよし','あいうえお','あかさ','あいう','かきく','ごんだ','くじらい','しおり','ジェロニモ'[:0] or 'あめみや','がぎぐ','わをん'):
        for m in(1,2,4):
            e=enc(s,m); p=-1
            for d in(0,):
                while (p:=b.find(e,p+1))>=0: print(s,m,hex(B+p),b[max(0,p-8):p+24].hex())
