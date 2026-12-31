import subprocess,sys,numpy as np
from PIL import Image
# sheet.py out scale spp cols t1 t2 ...
o,sc,spp,cols=sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4]);ts=list(map(float,sys.argv[5:]))
W=int(1920*sc)//2*2;H=int(804*sc)//2*2
r=[]
for t in ts:
    f=round(t*24);r.append(np.frombuffer(subprocess.run(['work/film',str(f),str(f+1),'1',str(sc),spp],capture_output=True).stdout,np.uint8).reshape(H,W,3))
while len(r)%cols:r.append(np.zeros((H,W,3),np.uint8))
Image.fromarray(np.vstack([np.hstack(r[i:i+cols]) for i in range(0,len(r),cols)])).save(o)
