import sys,pickle,collections,glob,os,numpy as np; sys.path.insert(0,'tools'); import gsf,snb
from PIL import Image,ImageDraw,ImageFont
keys,use,res=pickle.load(open('work/ocr.pkl','rb')); F=gsf.fonts(); I={k:i for i,k in enumerate(keys)}; n=collections.Counter()
for d in(1,2):
    for p in glob.glob(f'work/orig{d}/*.SNB'):
        nm=os.path.basename(p)[:-4]; f=F.get((d,nm)) or F.get((d,'Z' if nm=='MENU' else nm[0]))
        for x in snb.parse(open(p,'rb').read())[0]:
            if x[1]=='t': n[I[f[x[2]][:3]]]+=1
pickle.dump(n,open('work/freq.pkl','wb'))
o=[i for i,_ in n.most_common()]; T=sum(n.values())
sus=[i for i in o if (res[i][0][1]<.75 or res[i][0][1]-res[i][1][1]<.05) and res[i][0][0]!='　']
print('쓰인 그림',len(o),'의심',len(sus),'의심 사용 비율',sum(n[i] for i in sus)/T)
for t in(5,20,100): print(t,'회 이상 의심',sum(n[i]>=t for i in sus))
ft=ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc',20); sm=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',11)
pickle.dump(sus,open('work/sus.pkl','wb'))
C=20;R=16
for pg in range(0,min(len(sus),1600),C*R):
    im=Image.new('L',(C*78,R*56),255); D=ImageDraw.Draw(im)
    for q,i in enumerate(sus[pg:pg+C*R]):
        k=keys[i]; x=q%C*78; y=q//C*56; g=Image.fromarray(255-np.frombuffer(k[2],np.uint8).reshape(k[1],k[0])*17); s=38/max(k[0],k[1]); g=g.resize((round(k[0]*s),round(k[1]*s)),3); im.paste(g,(x+2,y+14)); D.text((x+2,y),str(pg+q),font=sm,fill=90); D.text((x+42,y+22),res[i][0][0],font=ft,fill=0)
        D.line((x+76,y,x+76,y+56),fill=200)
    im.save(f'work/sus_{pg//(C*R)}.png')
