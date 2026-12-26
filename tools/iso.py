# 원본 트랙 1(2352 바이트 섹터) ISO9660 읽기 — 읽기 전용
import struct,sys,os,glob
D='D:/hospi/My Documents/한글패치/SS/ss/'
def src(n): return glob.glob(D+'Sound Novel Machi*Disc %d*/*(Track 1).bin'%n)[0]
class Disc:
    def __init__(s,n):
        s.f=open(src(n),'rb'); s.files={}
        r=s.sec(16)[156:190]; s.walk(struct.unpack('>I',r[6:10])[0],struct.unpack('>I',r[14:18])[0],'')
    def sec(s,l):
        s.f.seek(l*2352); b=s.f.read(2352); return b[24:2072] if b[15]==2 else b[16:2064]
    def read(s,l,n): return b''.join(s.sec(l+i) for i in range((n+2047)//2048))[:n]
    def walk(s,l,n,p):
        d=s.read(l,n)
        for o in range(0,n,2048):
            while o<n and d[o]:
                L=d[o]; e=d[o:o+L]; lba,=struct.unpack('>I',e[6:10]); sz,=struct.unpack('>I',e[14:18]); nm=e[33:33+e[32]]
                if nm not in(b'\0',b'\1'):
                    nm=p+nm.decode('ascii').split(';')[0]
                    if e[25]&2: s.walk(lba,sz,nm+'/')
                    else: s.files[nm]=(lba,sz,e[25])
                o+=L
                if o%2048==0: break
    def get(s,n): return s.read(*s.files[n][:2])
if __name__=='__main__':
    for n in(1,2):
        d=Disc(n); print('== disc',n,len(d.files),d.sec(0)[:0x100].decode('latin1'))
        for k,v in sorted(d.files.items(),key=lambda x:x[1][0]): print(k,*v)
