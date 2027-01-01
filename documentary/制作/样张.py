"""整集检查：样张.py 集号 [每隔几秒=8] [起秒 止秒] —— 并行抽帧，拼成 work/NN/样张-K.jpg，并报出错误、慢帧。"""
import sys,base64,io,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
H=Path(__file__).resolve().parent
def shots(a):
    ep,ts=a; from playwright.sync_api import sync_playwright; from PIL import Image
    r,errs=[],set()
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',args=['--disable-gpu','--allow-file-access-from-files']); pg=b.new_page(); pg.on('pageerror',lambda e:errs.add(str(e)[:200]))
        pg.goto((H/f'film/ep{ep:02d}.html').as_uri()+'?cinetic=render')
        try: pg.evaluate('cinetic.ready')
        except Exception as e: return r,[str(e)[:300]]+list(errs)
        for t in ts:
            try: ms,u=pg.evaluate('f=>{const s=performance.now();cinetic.draw(f,f);const u=cinetic.canvas.toDataURL("image/jpeg",.9);return[performance.now()-s,u]}',round(t*30))
            except Exception as e: errs.add(f'{t:.1f}s '+str(e)[:260].replace('\n',' ')); continue
            im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).resize((480,270)); o=io.BytesIO(); im.save(o,'JPEG',quality=88); r.append((t,ms,o.getvalue()))
        b.close()
    return r,list(errs)
if __name__=='__main__':
    from PIL import Image,ImageDraw
    ep=int(sys.argv[1]); st=float(sys.argv[2]) if len(sys.argv)>2 else 8; D=json.loads((H/f'film/ep{ep:02d}.js').read_text()[10:-2])['dur']; a=float(sys.argv[3]) if len(sys.argv)>3 else 0; z=float(sys.argv[4]) if len(sys.argv)>4 else D
    T=[]; t=a+st/2
    while t<z: T.append(t); t+=st
    n=min(24,len(T))
    with ProcessPoolExecutor(n) as ex: R=list(ex.map(shots,[(ep,T[i::n]) for i in range(n)]))
    F=sorted(x for r,_ in R for x in r); E=sorted({e for _,q in R for e in q}); W=H/f'work/{ep:02d}'; W.mkdir(parents=True,exist_ok=True); [x.unlink() for x in W.glob('样张-*.jpg')]
    for k in range(0,len(F),20):
        g=F[k:k+20]; sh=Image.new('RGB',(480*4,270*((len(g)+3)//4)))
        for i,(t,ms,d) in enumerate(g): sh.paste(Image.open(io.BytesIO(d)),(i%4*480,i//4*270)); ImageDraw.Draw(sh).text((i%4*480+6,i//4*270+6),f'{t:.0f}s',fill=(120,255,120))
        sh.save(W/f'样张-{k//20+1}.jpg',quality=84)
    print(f'第{ep}集 抽 {len(F)}/{len(T)} 帧，最慢 {max((m,t) for t,m,_ in F) if F else None}'); [print('错误',e) for e in E]
