# 화면 배치 흉내: 0x06015C68 규칙(왼쪽 16, 오른쪽 303, 부호 매달림 313, 아래 198, 줄 간격 = 글자 줄 높이+5)
L,R,HANG,TOP,BOT=16,303,313,20,198
def flow(glyphs,left=L):
    """glyphs: [(글꼴번호,폭) 또는 '\n'] → [(시작x, 끝x)] 줄 목록"""
    x=left; out=[]
    for g in glyphs:
        if g=='\n': out.append(x); x=left; continue
        n,w=g; e=x+w+2; p=n<=16 and not 9<=n<=11
        if e>R and not(p and e<=HANG) and x>left: out.append(x); x=left
        x+=w+1+(5 if n==1 else 0)
    out.append(x); return out
