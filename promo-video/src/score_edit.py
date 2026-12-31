"""把 Trailer (Alexander Nakarada) 剪成 62 秒，并输出每帧响度包络供画面使用。"""
import subprocess,numpy as np,wave
sr=48000;DUR=62.0
raw=subprocess.run(['ffmpeg','-v','error','-i','audio/trailer.mp3','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
x=np.frombuffer(raw,np.float32).reshape(-1,2)
P=32/9*1.0            # 两小节 @135BPM = 3.5556 s
# (影片起点, 源起点, 源终点)；接点均在重拍前 12ms
S=[(0,.52,9.54),(9.02,13.56,17.59+3*P+P+3*P)]
f=9.02+S[1][2]-S[1][1]                      # 37.94
b=17.59+11*P                                # 56.70
S.append((f,b,b+2*P+2*P)); f+=4*P           # 停顿 + 高潮两句
c=17.59+21*P                                # 92.26
S.append((f,c,c+DUR-f))
out=np.zeros((int(DUR*sr),2),np.float32);pre=int(.012*sr);xf=int(.010*sr)
for k,(ft,a,e) in enumerate(S):
    i0=int(round(a*sr))-(pre if k else 0);i1=int(round(e*sr))-(pre if k<len(S)-1 else 0)+xf
    o=int(round(ft*sr))-(pre if k else 0)
    seg=x[i0:i1].copy();r=np.linspace(0,np.pi/2,xf)[:,None]
    if k:seg[:xf]*=np.sin(r)
    if k<len(S)-1: seg[-xf:]*=np.cos(r)
    n=min(len(seg),len(out)-o);out[o:o+n]+=seg[:n]
fo=int(1.6*sr);out[-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))[:,None]
out.tofile('work/score.f32')
m=(out**2).mean(1);N=int(DUR*24)
env=np.sqrt([m[int(i*sr/24):int((i+1)*sr/24)].mean() for i in range(N)])
np.savetxt('work/env.txt',env/env.max(),fmt='%.4f')
print([tuple(round(v,3) for v in s) for s in S]);print('env',' '.join(f'{v:.2f}' for v in (env/env.max())[::12]))
