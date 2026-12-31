"""抽帧成样张：抽帧.py 集号 输出.jpg 秒|字词 …（写字词则取旁白念到它的时刻，可加 +秒）"""
import sys,base64,io,re
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ep,out,ts=int(sys.argv[1]),sys.argv[2],sys.argv[3:]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--disable-gpu','--allow-file-access-from-files']); pg=b.new_page()
    pg.on('pageerror',lambda e:print('ERR',e)); pg.goto((Path(__file__).resolve().parent/f'film/ep{ep:02d}.html').as_uri()+'?cinetic=render'); pg.evaluate('cinetic.ready'); ims=[]
    for x in ts:
        m=re.match(r'^([\d.]+)$',x); w,_,d=x.partition('+'); t=float(x) if m else pg.evaluate('w=>Q(w)',w)+float(d or .8)
        ms,u=pg.evaluate('f=>{const s=performance.now();cinetic.draw(f,f);const u=cinetic.canvas.toDataURL("image/jpeg",.9);return[performance.now()-s,u]}',round(t*30))
        ims.append(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).resize((640,360))); print(x,f'{t:.1f}s {ms:.0f}ms',end=' | ')
    b.close()
c=3; sh=Image.new('RGB',(640*c,360*((len(ims)+c-1)//c)))
for i,m in enumerate(ims): sh.paste(m,(i%c*640,i//c*360))
sh.save(out,quality=86); print()
