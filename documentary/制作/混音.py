"""旁白 + 配乐 + 合成音效 → work/NN/mix.wav（48k 立体声）。用法：混音.py 集号。音效表在 声01.py 等文件里，时间按旁白的词来定。"""
import numpy as np, subprocess, sys, json, os, importlib.util, wave
os.chdir(os.path.dirname(os.path.abspath(__file__))); N=int(sys.argv[1]); W=f'work/{N:02d}'; SR=48000; rng=np.random.default_rng(7)
EP=json.loads(open(f'film/ep{N:02d}.js').read()[len('window.EP='):-2]); n=SR*EP['dur']; ROWS=[r for s in EP['scenes'] for r in s['say']]
def Q(s):
    for a,b,x in (r[:3] for r in ROWS):   # 采访行有第四列（说话人）
        i=x.find(s)
        if i>=0: return a+(b-a)*i/len(x)
    raise SystemExit('找不到：'+s)
def ff(f,ss=0,d=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
os.makedirs(W,exist_ok=True); tmp=lambda k:np.memmap(f'{W}/{k}.tmp',np.float32,'w+',shape=(n,2)); bed,fx=tmp('bed'),tmp('fx')   # 放磁盘，不占内存
def music(f,at,end,src=0,db=0,fi=3,fo=5):
    """配乐 f 从 src 秒起，铺在 at–end，首尾淡入淡出"""
    m=ff(f'../样片/audio/{f}.mp3',src,end-at); i=int(at*SR); m=m[:n-i].copy(); k=np.arange(len(m),dtype=np.float32)/SR; m*=(np.minimum(1,k/fi)*np.clip((k[-1]-k)/fo,0,1)*10**(db/20))[:,None]; bed[i:i+len(m)]+=m
def put(x,at,db,pan=0.):
    i=int(at*SR); x=x[:max(0,n-i)]
    if len(x)<2: return
    g=10**(db/20)/max(1e-9,abs(x).max()); th=(pan+1)*np.pi/4; fx[i:i+len(x)]+=(np.stack([x*np.cos(th),x*np.sin(th)],1)*g*1.41).astype(np.float32)
T=lambda d:np.arange(int(d*SR))/SR
def bead(p=1.): u=T(.35); return np.sin(2*np.pi*1850*p*u)*np.exp(-u*55)+.6*np.sin(2*np.pi*3120*p*u)*np.exp(-u*80)+.35*np.sin(2*np.pi*760*p*u)*np.exp(-u*40)+.5*rng.normal(size=len(u))*np.exp(-u*700)
def boom(f=46,d=3.5): u=T(d); return np.sin(2*np.pi*(f*u+3*(1-np.exp(-u*9))))*np.exp(-u*1.5)*np.minimum(1,u*400)
def bell(f,d=2.6): u=T(d); return sum(a*np.sin(2*np.pi*f*k*u)*np.exp(-u*q) for k,a,q in((1,1,1.8),(2.01,.4,3),(3.02,.18,5)))*np.minimum(1,u*300)
def noise(d,lo,hi,shape):
    k=int(d*SR); F=np.fft.rfft(rng.normal(size=k)); f=np.fft.rfftfreq(k,1/SR); F*=np.exp(-((np.log(f+1)-np.log((lo*hi)**.5))/(np.log(hi/lo)/2))**2); return np.fft.irfft(F,k)*shape(np.linspace(0,1,k))
rise=lambda p:p**3*np.minimum(1,(1-p)*25); hump=lambda p:np.sin(np.pi*p)**2; flat=lambda p:np.minimum(1,np.minimum(p,1-p)*8)
def switch(on=1): u=T(.12); return rng.normal(size=len(u))*np.exp(-u*500)+.8*np.sin(2*np.pi*(1500 if on else 950)*u)*np.exp(-u*70)
def key(): u=T(.09); return rng.normal(size=len(u))*np.exp(-u*160)+.7*np.sin(2*np.pi*210*u)*np.exp(-u*60)
def pad(d,fs):
    u=T(d); e=np.minimum(1,np.minimum(u/5,(d-u)/6)).clip(0); return sum(np.sin(2*np.pi*f*u+k)*(.7+.3*np.sin(2*np.pi*.07*u+k*2)) for k,f in enumerate(fs))*e
S={s['name']:s for s in EP['scenes']}
def auto(src=(0,0),low=()):
    """第 2 集起的通用铺底：两首配乐逐场交替，每三场留一场只铺长音；场首一声低音。low 为要安静的场次（从 1 数）"""
    L=[x['name'] for x in EP['scenes']]; cur={'panthalassa':src[0],'eunoia':src[1]}; CH=((98,146.8,196,233.1),(110,164.8,220,329.6),(130.8,196,261.6,392))
    for i,k in enumerate(L):
        a,b=S[k]['a'],S[k]['b']
        if i: put(boom(46-i%3*4,3),a+.3,-22)
        if i+1 in low or i%3==2: put(pad(b-a,CH[i%3]),a,-33)
        else:
            f='panthalassa' if i%3==0 else 'eunoia'; d=b-a+3; T=LEN[f]
            if cur[f]+d>T-4: cur[f]=0
            music(f,a+.2,min(b+2.5,EP['dur']),cur[f],-1,3,4); cur[f]+=d*.8
LEN={f:float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'../样片/audio/{f}.mp3'],capture_output=True,text=True,check=True).stdout) for f in('panthalassa','eunoia')}
def keys(w,n=14,gap=.13,db=-30): [put(key(),Q(w)+i*gap+rng.random()*.04,db,rng.uniform(-.3,.3)) for i in range(n)]
def clicks(w,n=20,gap=.1,db=-34): [put(switch(i%2),Q(w)+i*gap,db,rng.uniform(-.7,.7)) for i in range(n)]
def ding(w,f=523,d=2.2,db=-25,dt=0): put(bell(f,d),Q(w)+dt,db)
def hit(w,db=-17,dt=0,f=46): put(boom(f,3),Q(w)+dt,db)
def whoosh(w,db=-27,d=1.6,dt=-.6): put(noise(d,300,4000,hump),Q(w)+dt,db)
def amb(w,d,lo=80,hi=600,db=-32,dt=0): put(noise(d,lo,hi,flat),Q(w)+dt,db)
def rainy(w,d,db=-33): put(noise(d,900,7000,flat),Q(w),db)
def chord(w,db=-26,dt=0): [put(bell(f,3),Q(w)+dt+i*.16,db) for i,f in enumerate((392,523,659))]
def buzz(w,db=-26): put(bell(207,1.8),Q(w),db)
exec(compile(open(f'声{N:02d}.py').read(),f'声{N:02d}.py','exec'))
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{W}/voice.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32); v=np.pad(v[:n],(0,max(0,n-len(v))))
# 旁白出现时压低配乐
h=SR//50; e=np.sqrt(np.add.reduceat(v**2,np.arange(0,n,h))/h)>.004; t=1.; duck=np.empty(len(e),np.float32)
hold=np.convolve(e,np.ones(35),'full')[17:17+len(e)]>0
for i,q in enumerate(hold): g=.30 if q else 1.; t+=(g-t)*(.10 if g<t else .022); duck[i]=t
u=T(.9); ir=np.exp(-u*7)*rng.normal(size=len(u))*.012                        # 一点房间感
B=1<<19; L=1<<20; IR=np.fft.rfft(ir,L); tail=np.zeros(L-B); hx=np.arange(len(duck))
P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','acompressor=threshold=-20dB:ratio=2:attack=15:release=250','-c:a','pcm_f32le',f'{W}/pre.wav'],stdin=subprocess.PIPE)
for i in range(0,n,B):                                                       # 分块混合，边算边写
    x=v[i:i+B]; m=len(x); w=np.fft.irfft(np.fft.rfft(x,L)*IR,L); w[:L-B]+=tail; tail=w[B:].copy()
    d=np.interp(np.arange(i,i+m)/h,hx,duck)[:,None]
    P.stdin.write((bed[i:i+m]*d*.42+fx[i:i+m]*(.55+.45*d)*.8+(x*1.35+w[:m]*.35)[:,None]).astype(np.float32).tobytes())
P.stdin.close(); assert P.wait()==0
# 全片用同一个音量。不用单遍 loudnorm：它会把没有旁白的安静处放大二十分贝，底噪变成“呜呜”声
r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f'{W}/pre.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True,check=True).stderr
g=-16-float(r[r.rindex('I:')+2:].split()[0]); print(f'固定增益 {g:+.1f} dB')
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{W}/pre.wav','-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.8:attack=3:release=80:level=0,aresample=48000','-c:a','pcm_s16le',f'{W}/mix.wav'],check=True); os.remove(f'{W}/pre.wav')
for k in('bed','fx'): os.remove(f'{W}/{k}.tmp')
import resource; print('完成',EP['dur'],'秒，内存峰值',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,'MB')
