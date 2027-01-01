"""整集小尺寸预览（不是正片）：预览.py 集号 起秒 止秒 输出.mp4 —— 1280×720，每秒 15 帧，无声"""
import sys,base64,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
ep,a,b,out=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
with sync_playwright() as p:
    br=p.chromium.launch(channel='chrome',args=['--disable-gpu','--allow-file-access-from-files']); pg=br.new_page(); pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto((Path(__file__).resolve().parent/f'film/ep{ep:02d}.html').as_uri()+'?cinetic=render'); pg.evaluate('cinetic.ready')
    pg.evaluate("()=>{const c=document.createElement('canvas');c.width=1280;c.height=720;const x=c.getContext('2d');window.shot=f=>{cinetic.draw(f,f);x.drawImage(cinetic.canvas,0,0,1280,720);return c.toDataURL('image/jpeg',.85).split(',')[1]}}")
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','15','-i','-','-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
    for i in range(round(a*15),round(b*15)): ff.stdin.write(base64.b64decode(pg.evaluate('f=>shot(f)',i*2)))
    ff.stdin.close(); assert ff.wait()==0; br.close()
