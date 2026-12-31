"""配乐剪辑 + 代码合成音效 → work/mix.wav（48k 立体声）"""
import numpy as np, subprocess, sys
SR,DUR=48000,178; n=SR*DUR; rng=np.random.default_rng(7)
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
m=load('audio/panthalassa.mp3')
# 剪辑：影片 0–158s 用原曲开头；之后接原曲结尾段。在 ±4s 内找波形包络最吻合的接点
CUT,X,SRC=158,2.0,330
env=lambda a:np.sqrt(np.add.reduceat((a.mean(1))**2,np.arange(0,len(a),480))/480)
sp=lambda s,d=6:np.maximum(np.diff(np.log(env(m[int(s*SR):int((s+d)*SR)])+1e-4)),0)
ref=sp(CUT-3); best=max(np.arange(SRC-4,SRC+4,.01),key=lambda s:np.corrcoef(ref,sp(s-3)[:len(ref)])[0,1]); print('接点',CUT,'→',round(best,2))
bed=np.zeros((n,2)); a=int((CUT+X/2)*SR); bed[:a]=m[:a]; b0=int((CUT-X/2)*SR); s0=int((best-X/2)*SR); L=min(n-b0,len(m)-s0); w=int(X*SR); r=np.linspace(0,np.pi/2,w)[:,None]
tail=m[s0:s0+L].copy(); tail[:w]*=np.sin(r); bed[b0:a]*=np.cos(r); bed[b0:b0+L]+=tail
t=np.arange(n)/SR; bed*=(np.interp(t,[0,3,30,120,132,150,168,175.5,178],[.8,.9,.8,.8,.95,1,.8,.35,0]))[:,None]
fx=np.zeros((n,2))
def put(x,at,db,pan=0.):
    i=int(at*SR); x=x[:max(0,n-i)]; g=10**(db/20)/max(1e-9,abs(x).max()); th=(pan+1)*np.pi/4; fx[i:i+len(x)]+=np.stack([x*np.cos(th),x*np.sin(th)],1)*g*1.41
T=lambda d:np.arange(int(d*SR))/SR
def bead(p=1.): u=T(.35); return (np.sin(2*np.pi*1850*p*u)*np.exp(-u*55)+.6*np.sin(2*np.pi*3120*p*u)*np.exp(-u*80)+.35*np.sin(2*np.pi*760*p*u)*np.exp(-u*40)+.5*rng.normal(size=len(u))*np.exp(-u*700))
def boom(f=46,d=3.5): u=T(d); return np.sin(2*np.pi*(f*u+18*(1-np.exp(-u*9))/9*1.5))*np.exp(-u*1.5)*np.minimum(1,u*400)
def bell(f,d=2.6): u=T(d); return sum(a*np.sin(2*np.pi*f*k*u)*np.exp(-u*q) for k,a,q in((1,1,1.8),(2.01,.4,3),(3.02,.18,5)))*np.minimum(1,u*300)
def noise(d,lo,hi,shape):
    k=int(d*SR); F=np.fft.rfft(rng.normal(size=k)); f=np.fft.rfftfreq(k,1/SR); F*=np.exp(-((np.log(f+1)-np.log((lo*hi)**.5))/(np.log(hi/lo)/2))**2); x=np.fft.irfft(F,k); return x*shape(np.linspace(0,1,k))
rise=lambda p:p**3*np.minimum(1,(1-p)*25); hump=lambda p:np.sin(np.pi*p)**2
def switch(on): u=T(.12); return rng.normal(size=len(u))*np.exp(-u*500)+.8*np.sin(2*np.pi*(1500 if on else 950)*u)*np.exp(-u*70)
put(noise(2.7,900,5000,hump),.8,-34)
for h,d in((5,-13),(5.75,-20),(6.2,-26)): put(bead(),h,d); 
put(boom(),5,-16); put(bell(392),11.1,-25)
for a,s in((22,1),(23.5,0),(25,1),(26.5,0),(28,1),(29.5,0)): put(switch(s),a,-18,.2 if s else -.2)
for i in range(90): p=i/90; put(switch(i%2),31+3.2*p**.7,-36+5*np.sin(np.pi*p),rng.uniform(-.8,.8))
put(noise(3,300,3000,rise),31.2,-28)
for a in(36.2,42,46.7,51.2): put(noise(1.6,1200,7000,hump),a-1.2,-32)
for i in range(40): put(bell(rng.choice([784,988,1175,1568]),.9),59+rng.random()*5.4,-39,rng.uniform(-.8,.8))
put(noise(3.2,120,1500,rise),66.2,-26); put(boom(41,4),69.4,-17)
E0,EL=80,6.3
for i in range(26): put(bead(rng.uniform(.9,1.12)),80.6+i*.19+rng.random()*.08,-25-rng.random()*7,rng.uniform(-.7,.7))
for i in range(1,6): put(noise(1.2,250,4000,rise),E0+i*EL-1.2,-24); put(boom(44,2),E0+i*EL,-19)
for i in range(40): put(switch(0),86.6+i*.14,-34)
for i in range(3): put(bell(1175,1.2),100.4+i*2.1,-27)
put(bell(660,2.4),106.2,-24); put(bell(990,2),108.3,-29)
put(bell(392),123.6,-24); put(bell(588),127.6,-22); put(boom(50),127.6,-17)
sea=noise(38,150,2500,lambda p:np.minimum(1,p*7)*np.minimum(1,(1-p)*9)*(.62+.38*np.sin(p*2*np.pi*6))); put(sea,131.5,-29,-.25); put(np.roll(sea,SR*7),131.5,-30,.25)
put(noise(1.4,120,900,hump),139.7,-20,-.2); put(boom(38,4),152.8,-15)
put(bead(),171,-14); 
y=bed*.62+fx
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15:TP=-1.8:LRA=14:linear=true','-ar','48000','-c:a','pcm_s24le','work/mix.wav'],input=y.astype(np.float32).tobytes(),check=True)
