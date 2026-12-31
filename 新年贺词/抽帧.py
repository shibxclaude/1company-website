"""一次浏览器会话抽取多帧拼成样张：抽帧.py 输出.jpg 秒 秒 ..."""
import sys,base64,time,io
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
out,ts=sys.argv[1],[float(x) for x in sys.argv[2:]]
root=Path(__file__).resolve().parent/'film'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--disable-gpu','--allow-file-access-from-files'])
    pg=b.new_page(); pg.on('pageerror',lambda e:print('ERR',e)); pg.goto((root/'index.html').as_uri()+'?cinetic=render'); pg.evaluate('cinetic.ready')
    ims=[]
    for t in ts:
        s=time.time(); d=pg.evaluate('f=>{cinetic.draw(f,f);return cinetic.canvas.toDataURL("image/jpeg",.92)}',round(t*30))
        ims.append(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).resize((960,540))); print(t,f'{time.time()-s:.2f}s',end=' | ')
    b.close()
c=2; sh=Image.new('RGB',(960*c,540*((len(ims)+c-1)//c)))
for i,m in enumerate(ims): sh.paste(m,(i%c*960,i//c*540))
sh.save(out,quality=88)
