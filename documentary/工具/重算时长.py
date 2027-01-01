# 改稿以后运行：按字数重算还没有【定时】的各集时长，并更新总纲
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
import re,glob,subprocess,sys
sys.path.insert(0,'工具'); import importlib; m=importlib.import_module('排时间码')
for f in sorted(glob.glob('剧本/第*.md')):
    t=open(f).read()
    if '【定时】' in t: continue
    sc=re.split(r'(?m)^### ',t)[1:]; n=sum(m.words(s) for s in sc); v=sum(m.secs(s) for s in sc)
    T=round((n/257*60+v+150)/10)*10; t,c=re.subn(r'【总长】\d+',f'【总长】{T}',t); assert c==1,f
    open(f,'w').write(t)
o=subprocess.run(['python3','工具/排时间码.py'],capture_output=True,text=True); print(o.stdout,o.stderr)
z=open('00-总纲.md').read()
for l in o.stdout.split('\n'):
    a=re.match(r'第(\d+)集-(.+?)  .*?字/([\d.]+)分  采访([\d.]+)分  画面音乐留白([\d.]+)分',l)
    if a: z,c=re.subn(rf'(?m)^\| {int(a[1])} .*$',f'| {int(a[1])} {a[2]} | {a[3]} 分 | {a[4]} 分 | {a[5]} 分 |',z,count=1); assert c==1
open('00-总纲.md','w').write(z)
