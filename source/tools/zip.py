"""python3 dollhouse/tools/zip.py [out.zip]   The doll house in one archive: a page that runs on its own, the model, the pictures, the source."""
import os,re,subprocess,sys,zipfile;from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'dollhouse';out=Path(sys.argv[1] if len(sys.argv)>1 else D/'famu-duoduo-dollhouse.zip').resolve();web=R/'.work/doll/web'
subprocess.run(['npx','vite','build','--config','dollhouse/vite.config.js','--logLevel','error'],cwd=R,check=True)
PY='''"""Opens the doll house. A page may not read its own model straight from the disk, so this serves the folder to this computer only."""
import functools,http.server,mimetypes,os,socketserver,threading,webbrowser
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),"web"));mimetypes.add_type("text/javascript",".js");mimetypes.add_type("application/wasm",".wasm");mimetypes.add_type("image/webp",".webp")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
class S(socketserver.ThreadingMixIn,http.server.HTTPServer):daemon_threads=True
s=S(("127.0.0.1",0),H);u="http://127.0.0.1:%d/"%s.server_port;print("Doll house:",u,"  (Ctrl+C to stop)",flush=True)
if not os.environ.get("NO_BROWSER"):threading.Timer(.4,webbrowser.open,[u]).start()
try:s.serve_forever()
except KeyboardInterrupt:pass
'''
TXT='''Famu 和 DuoDuo 的娃娃屋

怎麼開
  Mac      點兩下「開啟娃娃屋.command」。第一次若被擋下，按右鍵選「打開」。
  Windows  點兩下「open-dollhouse.bat」。
  兩者都需要電腦裡有 Python 3。會自動開瀏覽器，關掉黑色視窗就停止。
  也可以把 web 資料夾整個放上任何網站空間。

裡面有什麼
  web/              網頁版。可轉動、切換位置、調白天夜晚、開關燈和電器、和 Famu 與多多互動
  dollhouse.glb     房子的 3D 模型，帶貼圖，Blender 等軟體可直接開。不含角色，也不含烘焙好的光
  stills/           路徑追蹤的成品圖
  source/           原始碼與設計筆記（README.md）。重烘需要原專案的物件庫，這裡沒有附
'''
n=0;top='famu-duoduo-dollhouse/'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    def add(p,a):
        global n;z.write(p,top+a,zipfile.ZIP_STORED if p.suffix in('.glb','.webp','.jpg','.png') else zipfile.ZIP_DEFLATED);n+=1
    def text(a,s,x=0o644):
        i=zipfile.ZipInfo(top+a,(2026,12,24,9,0,0));i.external_attr=(0o100000|x)<<16;i.compress_type=zipfile.ZIP_DEFLATED;i.create_system=3;z.writestr(i,s)
    tree=lambda d,to,skip=():[add(p,to+str(p.relative_to(d))) for p in sorted(d.rglob('*')) if p.is_file() and p.name!='.DS_Store' and '__pycache__' not in p.parts and p.name not in skip]
    tree(web,'web/');tree(D/'public','web/public/',('dollhouse.glb',));add(D/'public/dollhouse.glb','dollhouse.glb');tree(D/'stills','stills/')
    for k in ('src','blender','tools'):tree(D/k,f'source/{k}/',('gpu.py',))   # gpu.py speaks to a private machine
    for k in ('index.html','vite.config.js'):add(D/k,'source/'+k)
    text('source/README.md',re.sub(r'\n## 5090\n.*?(?=\n## |\Z)','',(D/'README.md').read_text(),flags=re.S))   # without the notes on that machine
    add(R/'blender/trauma_kit.py','source/blender/trauma_kit.py')
    text('請先看我.txt','\ufeff'+TXT);text('serve.py',PY);text('開啟娃娃屋.command','#!/bin/sh\ncd "$(dirname "$0")" && exec python3 serve.py\n',0o755);text('open-dollhouse.bat','@echo off\r\ncd /d "%~dp0"\r\npy -3 serve.py || python serve.py\r\npause\r\n')
print(out,out.stat().st_size>>20,'MB',n,'files')
