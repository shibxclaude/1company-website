"""配乐剪辑 + 合成音效 → work/mix.wav"""
import re,sys
s=open('../documentary/样片/工具_混音.py').read()
s=s[:s.index("n=SR*DUR")].replace('DUR=48000,178','DUR=48000,180')+s[s.index("n=SR*DUR"):]
a=s.index("m=load("); b=s.index("fx=np.zeros"); c=s.index("sea=noise("); d=s.index("y=bed*")
s=s[:a]+'''m=load('../documentary/样片/audio/eunoia.mp3'); bed=m[84*SR:84*SR+n].copy(); t=np.arange(n)/SR
bed*=np.interp(t,[0,3,40,150,158,174,180],[0,1.3,.9,.85,1,.8,0])[:,None]
'''+s[b:s.index("put(noise(2.7")]+'''
F=[(8.1,-.6),(8.5,.6),(9.6,.3),(10.4,-.3),(12,.7),(13.4,-.7),(15,.5),(16.8,-.5),(18.4,.7),(158.5,-.6),(160.2,.6),(163,.7),(165.6,-.7),(168.6,-.5),(169.4,.5),(171,0)]
for q,p in F:
    put(noise(.8,900,3500,hump),q-.85,-38,p); put(boom(52,1.6),q,-20,p); put(noise(1.6,300,3000,lambda p:np.exp(-p*7)),q+.02,-29,p); put(noise(1.5,3000,9000,lambda p:np.sin(np.pi*p)*(rng.random(len(p))>.985)*6),q+.3,-34,p)
put(noise(2,900,6000,hump),6.2,-30); put(bell(523),8,-22); put(bell(784),8.12,-25); put(bell(392),24,-27)
for i in range(5): put(bell(660+110*i,1.2),51.5+i*.9,-28,-.5+i*.25)
for i in range(12): put(bead(1+i*.02),75.5+i*1.45,-27)
sea=noise(33,150,2500,lambda p:np.minimum(1,p*7)*np.minimum(1,(1-p)*9)*(.62+.38*np.sin(p*2*np.pi*5))); put(sea,125,-32)
put(bell(392),169.2,-22); put(bell(588),169.3,-25)
'''+s[d:]
exec(compile(s,'mix','exec'))
