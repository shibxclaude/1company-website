"""逐秒试画整集，只报错误不存图：试画.py 集号… （出片前跑，防止渲到一半中断）"""
import sys,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
H=Path(__file__).resolve().parent; N=10
def go(a):
    ep,ts=a; from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',args=['--disable-gpu','--allow-file-access-from-files']); pg=b.new_page()
        pg.goto((H/f'film/ep{ep:02d}.html').as_uri()+'?cinetic=render'); pg.evaluate('cinetic.ready')
        r=pg.evaluate('ts=>{const e=[];let n=0;for(const t of ts){const f=Math.round(t*30);try{cinetic.draw(f,f);cinetic.canvas.getContext("2d").getImageData(0,0,1,1);n++}catch(x){e.push([t,String(x).slice(0,200)])}}return[n,e]}',ts); b.close(); return r
if __name__=='__main__':
    for ep in map(int,sys.argv[1:]):
        D=json.loads((H/f'film/ep{ep:02d}.js').read_text()[10:-2])['dur']; T=[i+.5 for i in range(int(D))]
        with ProcessPoolExecutor(N) as ex: R=list(ex.map(go,[(ep,T[i::N]) for i in range(N)]))
        E=sorted(e for _,q in R for e in q); print(f'第{ep}集 试画 {sum(n for n,_ in R)}/{len(T)} 秒，错误 {len(E)}',E[:5],flush=True)
