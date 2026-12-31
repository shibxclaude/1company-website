import numpy as np,subprocess,glob,os
from PIL import Image
svg=glob.glob('../docs/一零logo*.svg')[0]
s=open(svg,encoding='utf-8').read();i=s.index('<svg')
os.makedirs('assets',exist_ok=True);open('assets/logo.svg','w',encoding='utf-8').write(s)
open('work/l.html','w',encoding='utf-8').write('<style>body{margin:0;background:transparent}</style>'+s[i:].replace('width="1000" height="657"','width="1000" height="657"',1))
subprocess.run(['google-chrome','--headless=new','--no-sandbox','--default-background-color=00000000','--screenshot=work/logo.png','--window-size=1000,657','file://'+os.path.abspath('work/l.html')],capture_output=True)
im=np.asarray(Image.open('work/logo.png').convert('RGBA'));a=im[...,3]
print(im.shape,'alpha',a.min(),a.max(),(a>128).mean(),'bounds',np.where(a.max(0)>40)[0][[0,-1]],np.where(a.max(1)>40)[0][[0,-1]])
im.tofile('work/logo.rgba')
ys,xs=np.where(a>160);r=np.random.default_rng(10);k=r.choice(len(ys),46000)
p=np.stack([xs[k]+r.random(len(k)),ys[k]+r.random(len(k))],1)
c=(im[ys[k],xs[k],:3]/255.)**2.2
np.hstack([p,c]).astype(np.float32).tofile('work/logo_pts.f32')
