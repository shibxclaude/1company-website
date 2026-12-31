"""虚化并压暗照片背景，不改动人物本身。用法：抠像.py 照片.jpg film/portrait.png"""
import sys,cv2,numpy as np
a=cv2.imread(sys.argv[1]); a=cv2.resize(a,(825,1100),interpolation=cv2.INTER_AREA)
m=np.full(a.shape[:2],cv2.GC_BGD,np.uint8)
cv2.ellipse(m,(418,620),(222,345),0,0,360,int(cv2.GC_PR_FGD),-1)
cv2.fillPoly(m,[np.array([[0,905],[240,800],[600,800],[825,930],[825,1100],[0,1100]])],int(cv2.GC_PR_FGD))
cv2.ellipse(m,(418,640),(178,285),0,0,360,int(cv2.GC_FGD),-1)
cv2.fillPoly(m,[np.array([[60,960],[250,870],[580,870],[760,960],[770,1100],[50,1100]])],int(cv2.GC_FGD))
cv2.grabCut(a,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
k=((m==1)|(m==3)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(k); k=(l==1+s[1:,4].argmax()).astype(np.uint8)*255
k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,9)))
# 头部用手工描边（针对这张照片），肩部用自动分割
P=np.array([[222,640],[217,600],[221,520],[232,458],[262,412],[305,370],[345,330],[395,311],[440,298],[488,308],[528,336],[566,376],[597,428],[610,490],[611,585],[616,604],[610,640],[606,700],[592,775],[572,840],[270,850],[246,780],[230,700]])
h=np.zeros_like(k); cv2.fillPoly(h,[P],255); k[:815]=h[:815]; k=np.maximum(k,h)
m=cv2.GaussianBlur(k,(0,0),2.2).astype(float)[...,None]/255
bg=cv2.GaussianBlur(cv2.inpaint(a,cv2.dilate(k,np.ones((25,25))),5,cv2.INPAINT_TELEA),(0,0),38).astype(float).mean(2,keepdims=True)*np.array([.20,.20,.52])  # 背景虚化压暗成酒红
cv2.imwrite(sys.argv[2],(a*m+bg*(1-m)).clip(0,255).astype(np.uint8))
