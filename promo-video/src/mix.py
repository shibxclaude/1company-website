"""配乐 + 自制低频/上升音效 + CC0 气流声 -> work/mix.wav，效果声单独输出。"""
import numpy as np,subprocess
from scipy import signal
from scipy.io import wavfile
sr=48000;D=62.0;n=int(D*sr);m=np.fromfile('work/score.f32',np.float32).reshape(-1,2).astype(float)
rng=np.random.default_rng(10);fx=np.zeros((n,2))
P=32/9;T=dict(h1=1.0,h2=5.01,c3=9.02,c4=13.05,c5=16.605,c6=20.16,c7=23.717,c8=27.272,c9=30.828,c9b=32.606,c10=34.384,c11=41.495,c12=45.05,c13=48.606,c14=52.161,c15=55.717,end=57.05)
def put(x,t,g=1,pan=0):
    if x.ndim==1:a=(pan+1)*np.pi/4;x=np.stack([x*np.cos(a),x*np.sin(a)],1)*1.414
    i=int(round(t*sr));j=max(0,-i);i=max(0,i);k=min(len(x)-j,n-i);fx[i:i+k]+=g*x[j:j+k]
def boom(d=2.6,f0=95,f1=31):
    t=np.arange(int(d*sr))/sr;f=f1+(f0-f1)*np.exp(-t*16);x=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*2.1)*np.minimum(1,t/.003)
    c=signal.sosfilt(signal.butter(2,[60,900],'band',fs=sr,output='sos'),rng.standard_normal(len(t)))*np.exp(-t*22)*.5
    return np.tanh((x+c)*1.5)*.8
def riser(d):
    t=np.arange(int(d*sr))/sr;u=t/d;w=rng.standard_normal((len(t),2));o=np.zeros_like(w)
    B=2048;win=np.hanning(B)[:,None]
    for i in range(0,len(t)-B,B//2):
        fc=250*(24**(i/len(t)));y=signal.sosfilt(signal.butter(2,[fc*.7,min(fc*1.5,20000)],'band',fs=sr,output='sos'),w[i:i+B],axis=0);o[i:i+B]+=y*win
    e=u**2.6*(1-np.clip((u-.985)/.015,0,1));tone=np.sin(2*np.pi*np.cumsum(55*2**(u*2))/sr)*.12
    return (o*.5+tone[:,None])*e[:,None]
def load(f):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
def whoosh(f,rate,t,g):
    x=load(f);x=signal.resample_poly(x,int(100*rate),100,axis=0);e=np.convolve(np.abs(x).mean(1),np.ones(960)/960,'same');put(x/np.abs(x).max(),t-np.argmax(e)/sr,g)
def tick(f,d=.35):
    t=np.arange(int(d*sr))/sr;return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t))*np.exp(-t*22)*np.minimum(1,t/.001)
for k,g in dict(h1=.55,h2=.42,c5=.25,c8=.60,c12=.65,c15=.60).items():put(boom(),T[k],g)
for k,g in dict(c4=.12,c6=.24,c9=.26,c9b=.24,c10=.22,c13=.22,c14=.22).items():whoosh('audio/w1800.wav' if k in('c6','c9','c10','c14') else 'audio/w1801.wav',1.9,T[k],g)
put(riser(2.6),T['c8']-2.6,.30);put(riser(2.3),T['c12']-2.3,.50);put(riser(3.2),T['c15']-3.2,.22)
for k in range(8):put(tick(1500+190*((k*5)%8)),9.02+.37+k*.17,.045,-.7+.2*k)     # 八个数据标签
put(tick(880,1.2),T['c5'],.12);put(tick(660,1.4),T['c11']+.45,.10)
b=boom(1.4,60,42)*.5
for q in(.9,1.8,2.7):put(b,T['c11']+q,.30)                                       # 停顿里的心跳
# 厅堂混响
t=np.arange(int(2.4*sr))/sr;ir=rng.standard_normal((len(t),2))*np.exp(-t*2.6)[:,None];ir=signal.sosfilt(signal.butter(1,[180,5200],'band',fs=sr,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([signal.fftconvolve(fx[:,c],ir[:,c])[:n] for c in(0,1)],1);fx=fx+.22*wet
fx[-int(.8*sr):]*=np.linspace(1,0,int(.8*sr))[:,None]
mix=m*.80+fx*.62
wavfile.write('work/mix_raw.wav',sr,mix.astype(np.float32));wavfile.write('work/fx.wav',sr,(fx*.62).astype(np.float32))
