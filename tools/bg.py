# 스테이트의 VDP2 NBG0/1(32768색, 칸 방식, 2워드 표) 그리기: python tools/bg.py 8
import sys,struct,numpy as np
from PIL import Image
def rgb(a):
    return np.stack([(a&31)<<3,((a>>5)&31)<<3,((a>>10)&31)<<3],-1).astype(np.uint8)
def layer(n,L):
    r=struct.unpack('>256H',open(f'work/mem/{n}/VDP2_REGS.bin','rb').read()); v=np.frombuffer(open(f'work/mem/{n}/VDP2_VRAM.bin','rb').read(),'>u2')
    pl=(r[(0x40+L*4)//2]&0x3F)|(((r[0x3C//2]>>(L*4))&7)<<6); base=(pl*0x4000%0x80000)//2
    im=np.zeros((224,352),np.uint16)
    for cy in range(28):
        for cx in range(44):
            q=base+(cy*64+cx)*2; w=int(v[q])<<16|int(v[q+1]); c=(w&0x7FFF)*32//2
            if c+64<=len(v): im[cy*8:cy*8+8,cx*8:cx*8+8]=v[c:c+64].reshape(8,8)
    return im
if __name__=='__main__':
    n=sys.argv[1]
    for L in(0,1): Image.fromarray(rgb(layer(n,L))).save(f'work/bg_{n}_{L}.png')
    b=open(f'work/mem/{n}/VDP1_VRAM.bin','rb').read(); o=0
    for i in range(40):
        w=struct.unpack_from('>16H',b,o)
        print(hex(o),[hex(x) for x in w[:15]])
        if w[0]&0x8000: break
        o=w[1]*8 if (w[0]>>12)&3==1 else o+32
