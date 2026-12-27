# -*- coding: utf-8 -*-
r"""사운드 노벨 마치 배포 묶음 — dist/Machi_KR_<VER>/ + zip. 검증: 원본 → xdelta 적용 → md5 = 빌드 결과.   python tools/make_dist.py"""
import hashlib,os,shutil,subprocess,sys,zipfile,glob
sys.path.insert(0,'C:/claude/utils'); import readme_head
from concurrent.futures import ThreadPoolExecutor
VER='v0.9'; NAME='Machi_KR_'+VER; X=r'C:\claude\utils\xdelta.exe'; ROMS='D:/hospi/My Documents/한글패치/SS/ss/'; D='dist/'+NAME
T=[]
for d in(1,2): p=glob.glob(ROMS+f'Sound Novel Machi*Disc {d}*/*(Track 1).bin')[0]; T.append((d,p,os.path.basename(p),f'build/disc{d}_track1.bin',f'{NAME}_Disc{d}.xdelta'))
def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        while b:=f.read(1<<22): h.update(b)
    return h.hexdigest().upper()
def one(t):
    d,o,n,b,x=t; subprocess.run([X,'-e','-9','-f','-B','268435456','-s',o,b,f'{D}/{x}'],check=True); tmp=f'work/chk{d}.bin'; subprocess.run([X,'-d','-f','-B','268435456','-s',o,f'{D}/{x}',tmp],check=True); m=md5(tmp); os.remove(tmp); assert m==md5(b); return md5(o),m
README='''{heads}사운드 노벨 마치(街) (세가 새턴 일본판 2장) 한글 패치 {ver}
============================================================


[ 적용 방법 ]

  1) 갖고 계신 원본의 (Track 1).bin 을 이 폴더에 복사 (두 장 모두)
  2) 한글패치_적용.bat 실행 → 이름 끝에 [KR] 이 붙은 파일이 만들어집니다
  3) 만든 파일 이름을 원본 트랙 1 이름으로 바꿔 넣고, 트랙 2번과 cue 는 그대로 쓰세요
     (파일 크기는 원본과 같습니다. 두 장 모두 패치해 주세요)

  직접 적용:
    xdelta.exe -d -s "원본 트랙 1" "패치 파일" "결과 파일"
  (Delta Patcher 같은 xdelta3 GUI 도구로 적용해도 됩니다. 원본이 다르면 xdelta 가 적용을 거부합니다.)


[ 바뀌는 것 ]

  - 여덟 주인공의 본편과 특별편 글 전체, 선택지, 팁(녹색 글자 풀이), 배드 엔딩
  - 메뉴·저장 이름·안내 문구, 범인 이름 입력 글자판
  - 사진·신문·퀴즈·암호문처럼 이야기에 필요한 그림 글자, 특별편의 제목과 말풍선
  - 암호문이 나오는 동영상의 글자, 노래 가사 자막(스태프 롤·엔딩)


[ 알려진 점 ]

  - 암호·퀴즈·말장난은 한글로 풀리도록 새로 짰습니다.
  - 거리 간판과 스태프 이름은 원문 그대로입니다.
  - 케이마 편 4장면(괴물이 글자를 먹는 화면)과 특별편의 잡지 표지 1장은 원문 그대로입니다.
  - 원본에서 저장한 기록과 섞어 쓰지 말고 처음부터 시작하시길 권합니다.
  - 이상한 곳이 있으면 알려 주세요.
'''
if __name__=='__main__':
    shutil.rmtree(D,ignore_errors=True); os.makedirs(D)
    with ThreadPoolExecutor(2) as ex: M=list(ex.map(one,T))
    heads=readme_head.head([(2,t[2],1,o,k) for t,(o,k) in zip(T,M)]); r=README.format(ver=VER,heads=heads); readme_head.check(r,2)
    blk=''.join(f'if exist "%~dp0{t[2]}" (\n  "%XD%" -d -f -B 268435456 -s "%~dp0{t[2]}" "%~dp0{t[4]}" "%~dp0{t[2][:-4]} [KR].bin"\n  if errorlevel 1 (\n    echo   [오류] 디스크 {t[0]} 패치 실패 - 원본이 다를 수 있습니다 - readme 의 원본md5 확인.\n    pause & exit /b 1\n  )\n  echo   디스크 {t[0]}: "{t[2][:-4]} [KR].bin"\n  set DONE=1\n)\n' for t in T)
    bat='@echo off\nchcp 949 >nul\nset "XD=%~dp0xdelta.exe"\nset DONE=0\n'+blk+'\nif "%DONE%"=="0" (\n  echo   [오류] 원본 트랙 파일을 이 폴더에 넣어 주세요 - readme 참고.\n  pause & exit /b 1\n)\necho   완료\npause\n'
    for f,s in(('readme.txt',r),('한글패치_적용.bat',bat)): open(f'{D}/{f}','wb').write(s.replace('\n','\r\n').encode('cp949'))
    shutil.copy(X,D+'/xdelta.exe'); z=f'dist/{NAME}.zip'
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as q:
        for f in sorted(os.listdir(D)): q.write(f'{D}/{f}',f'{NAME}/{f}')
    print(M,os.path.getsize(z),md5(z))
