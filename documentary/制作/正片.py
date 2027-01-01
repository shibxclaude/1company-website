"""高清正片：正片.py 集号 [--jobs 24] [--a 起秒 --b 止秒] [--out 文件]
1920×1080、30 帧。整集切成小段并行逐帧渲染（每段一个 Chrome），无损拼接后配上 work/NN/mix.wav。
断了重跑会跳过已完成的段；画面代码或时间线有改动时，段缓存按内容哈希自动作废。"""
import sys,base64,subprocess,argparse,hashlib,json,os,time,shutil
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
H=Path(__file__).resolve().parent; FPS=30
# 画面用无损 PNG 取帧，10 位转换后抖动到 8 位，色度多给码率：暗部渐变不出色带（2027-01-01 实测，JPEG 取帧会偏色）
VF='scale=out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p10le,scale=sws_dither=ed,format=yuv420p'
ENC=['-c:v','libx264','-preset','medium','-crf','15','-x264-params','aq-mode=3:aq-strength=1.0:deblock=-1,-1:chroma-qp-offset=-12']
def seg(ep,a,b,out,film):
    from playwright.sync_api import sync_playwright
    if out.exists(): return out.name,0
    t0=time.time(); tmp=out.with_suffix('.part.mp4'); errs=[]
    with sync_playwright() as p:
        br=p.chromium.launch(channel='chrome',args=['--disable-gpu','--allow-file-access-from-files']); pg=br.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto((film/f'ep{ep:02d}.html').as_uri()+'?cinetic=render'); pg.evaluate('cinetic.ready')
        pg.evaluate("()=>{window.shot=f=>{cinetic.draw(f,f);return cinetic.canvas.toDataURL('image/png').split(',')[1]}}")
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','png','-r',str(FPS),'-i','-','-vf',VF]+ENC+['-g','60','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-video_track_timescale','15360',str(tmp)],stdin=subprocess.PIPE)
        for f in range(a,b): ff.stdin.write(base64.b64decode(pg.evaluate('f=>shot(f)',f)))
        ff.stdin.close(); rc=ff.wait(); br.close()
    if rc or errs: raise RuntimeError(f'{out.name}: ffmpeg={rc} {errs[:2]}')
    tmp.rename(out); return out.name,time.time()-t0
if __name__=='__main__':
    P=argparse.ArgumentParser(); P.add_argument('ep',type=int); P.add_argument('--jobs',type=int,default=24); P.add_argument('--a',type=float,default=0); P.add_argument('--b',type=float); P.add_argument('--out'); A=P.parse_args(); n=f'{A.ep:02d}'
    EP=json.loads((H/f'film/ep{n}.js').read_text()[len('window.EP='):-2]); N=EP['dur']*FPS; a=round(A.a*FPS); b=min(N,round(A.b*FPS) if A.b else N)
    srcs=sorted(x for x in (H/'film').iterdir() if x.name in(f'ep{n}.js',f'v{n}.js',f'ep{n}.html','lib.js','props.js','props2.js','logo.svg','portrait.png'))
    h=hashlib.md5(b''.join(x.read_bytes() for x in srcs)+repr((VF,ENC)).encode()).hexdigest()[:10]; W=H/f'work/{n}/seg-{h}'; W.mkdir(parents=True,exist_ok=True); S=150*2; (W/'film').mkdir(exist_ok=True); [shutil.copy2(x,W/'film'/x.name) for x in srcs]   # 先存一份代码快照，渲染中途改代码不影响成片
    for old in W.parent.glob('seg-*'):
        if old!=W: shutil.rmtree(old)          # 只删本脚本以前生成的旧分段
    J=[(i,min(i+S,b)) for i in range(a,b,S)]; t0=time.time(); outs=[W/f'{x:06d}-{y:06d}.mp4' for x,y in J]
    with ProcessPoolExecutor(A.jobs) as ex:
        fs=[ex.submit(seg,A.ep,x,y,o,W/'film') for (x,y),o in zip(J,outs)]
        for k,f in enumerate(as_completed(fs),1):
            f.result()
            if k%20==0 or k==len(J): print(f'{k}/{len(J)} 段，{time.time()-t0:.0f} 秒',flush=True)
    (W/'list.txt').write_text(''.join(f"file '{o.name}'\n" for o in outs)); name=EP.get('title',''); out=Path(A.out or H/f'out/hd/第{A.ep}集-正片-1080p.mp4'); out.parent.mkdir(parents=True,exist_ok=True); mix=H/f'work/{n}/mix.wav'
    au=['-ss',str(a/FPS),'-t',str((b-a)/FPS),'-i',str(mix)] if mix.exists() else []
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(W/'list.txt')]+au+['-map','0:v']+(['-map','1:a','-c:a','aac','-b:a','320k'] if au else [])+['-c:v','copy','-movflags','+faststart',str(out)],check=True)
    for o in outs: o.unlink()          # 成片已生成，删掉本次的分段，省磁盘
    print('完成',out,f'{out.stat().st_size/1e6:.0f} MB，用时 {time.time()-t0:.0f} 秒')
