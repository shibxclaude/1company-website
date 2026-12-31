"""字幕字形 -> work/text.bin：每个字三档虚化，供渲染器做焦点入画。"""
import numpy as np,struct
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'
def font(w,s):
    for i in range(10):
        f=ImageFont.truetype(F%w,s,index=i)
        if f.getname()[0]=='Noto Sans CJK SC':return f
# id, 文本, 字号, 字距(em), 字重
T=[(0,'世界，由 1 和 0 写成',54,.30,'Regular'),(1,'数据，散落在城市各处',54,.30,'Regular'),
(2,'看得见，却连不起来',54,.30,'Regular'),(3,'2015，北京',62,.30,'Regular'),
(4,'一零科技，开始连接它们',54,.30,'Regular'),(5,'让分散的数据',60,.36,'Regular'),(6,'汇成一张网',92,.42,'Regular'),
(7,'物联网开发平台',54,.30,'Regular'),(8,'多维数据融合应用平台',54,.30,'Regular'),
(9,'当一座城市，开始思考',56,.34,'Regular'),(10,'国家高新技术企业',56,.34,'Regular'),
(11,'服务政务、警务与智慧城市',54,.30,'Regular'),
(12,'北京一零科技有限公司',52,.34,'Regular'),(13,'让分散的数据，汇成一张网',28,.36,'Regular'),(14,'www.yilinga.com',22,.14,'Regular'),
(20,'摄像头',22,.12,'Regular'),(21,'RFID 标签',22,.12,'Regular'),(22,'定位',22,.12,'Regular'),(23,'车辆',22,.12,'Regular'),
(24,'读写器',22,.12,'Regular'),(25,'证照',22,.12,'Regular'),(26,'视频',22,.12,'Regular'),(27,'手持机',22,.12,'Regular'),
(30,'感知层',30,.22,'Regular'),(31,'传输层',30,.22,'Regular'),(32,'业务应用层',30,.22,'Regular'),(33,'智能应用层',30,.22,'Regular')]
with open('work/text.bin','wb') as o:
    o.write(struct.pack('i',len(T)))
    for id,s,sz,tr,w in T:
        f=font(w,sz);pen=0;g=[]
        for ch in s:
            adv=f.getlength(ch)
            if ch!=' ':
                bb=f.getbbox(ch,anchor='ls');g.append((ch,pen,bb))
            # 全角逗号后的空白收紧
            pen+=adv*(.62 if ch in '，、' else 1)+(tr*sz if ch!=' ' else 0)
        L=g[0][1]+g[0][2][0];R=g[-1][1]+g[-1][2][2];mid=(L+R)/2
        o.write(struct.pack('iif',id,len(g),R-L))
        for ch,p,bb in g:
            pad=26;W=bb[2]-bb[0]+2*pad;H=bb[3]-bb[1]+2*pad
            im=Image.new('L',(W,H));ImageDraw.Draw(im).text((pad-bb[0],pad-bb[1]),ch,font=f,fill=255,anchor='ls')
            # 相对行中心的左上角；基线上移 .36em 使汉字视觉居中
            o.write(struct.pack('iiff',W,H,p+bb[0]-pad-mid,bb[1]-pad+.37*sz))
            for b in (0,3,9):o.write((im if b==0 else im.filter(ImageFilter.GaussianBlur(b))).tobytes())
        print(id,s,round(R-L))
# 官方 logo：透明底渲染 + 粒子采样
