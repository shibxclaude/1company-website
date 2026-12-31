"""把界面、画面、音乐和封装库合成一个文件 → 新年贺词模板.html。用法：生成.py（先有 ../work/mix.wav）"""
import subprocess,base64,struct,os,re
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('../work',exist_ok=True); A='../work/mix.aac'
subprocess.run(['ffmpeg','-v','error','-y','-i','../work/mix.wav','-map_metadata','-1','-ar','48000','-ac','2','-c:a','aac','-profile:a','aac_low','-b:a','160k','-f','adts',A],check=True)
d=open(A,'rb').read(); i=0; P=[]
while i<len(d):
    assert d[i]==0xff and d[i+1]&0xf0==0xf0; L=(d[i+3]&3)<<11|d[i+4]<<3|d[i+5]>>5; h=7 if d[i+1]&1 else 9; P.append(d[i+h:i+L]); i+=L
# 预览用的 m4a：mdat 在最前，数据包连续排列，导出时可直接切片
subprocess.run(['ffmpeg','-v','error','-y','-i',A,'-c','copy','-bsf:a','aac_adtstoasc','-map_metadata','-1','-fflags','+bitexact','-f','mp4','../work/mix.m4a'],check=True)
m=open('../work/mix.m4a','rb').read(); raw=b''.join(P); off=m.find(raw); assert off>0,'数据包不连续'
b=lambda x:base64.b64encode(x).decode()
s=open('界面.html').read(); mux=open('mp4-muxer.js').read(); assert '</script' not in mux
y=re.search(r'YEAR_DEFAULT',s); s=s.replace('YEAR_DEFAULT','2027').replace("document.getElementById('music')?.textContent||MUSIC","MUSIC")
s=s.replace('/*MUXER*/','/* mp4-muxer 5.2.2, MIT License, Copyright (c) 2023 Vanilagy */\n'+mux).replace('/*FILM*/',f'const MUSIC="{b(m)}",MOFF={off},SIZES="{b(struct.pack("<%dH"%len(P),*map(len,P)))}";\n'+open('画面.js').read())
open('../out/新年贺词模板.html','w').write(s); print(len(P),'个音频包',round(len(s)/1e6,1),'MB'); print('残留:',re.findall('史本夏|一零科技|许昌|yilinga|/home/',s))
