# 配音定时以后运行，例：python3 工具/配音收尾.py 13 14  写回实际时长、同步连读稿和总纲、检查重叠
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
import json,re,glob,sys
c=open('全20集旁白-连读稿.md').read(); g=open('00-总纲.md').read()
for n in map(int,sys.argv[1:]):
    p=glob.glob(f'剧本/第{n:02d}集*')[0]; L=open(p).read().split('\n'); E=json.loads(open(f'制作/film/ep{n:02d}.js').read()[10:-2]); d=E['dur']
    L[1]=re.sub(r'\d+ 分钟|\d+ 分 \d+ 秒',f'{d//60} 分 {d%60:02d} 秒',L[1]); L=[l for l in L if not l.startswith(('【总长】','【定时】'))]; L.insert(2,'【定时】已按真实配音排定'); open(p,'w').write('\n'.join(L))
    out=[L[0].replace('# ','## ',1)]
    for l in L[3:]:
        m=re.match(r'### \d+ (.*?)　\d',l)
        if m: out.append('**'+m[1]+'**')
        elif l.startswith('> 〔'): out.append(re.sub(r'〔(.+?)〕(.*)',r'〔采访，AI 演绎〕\1：\2',l[2:]))
        elif l.startswith('> ') and not l.startswith('> 【'): out.append(l[2:])
    i=c.index(out[0]); j=re.search(r'^## ',c[i+3:],re.M); j=i+3+j.start() if j else len(c); c=c[:i]+'\n\n'.join(out)+'\n\n'+c[j:]
    R=[x for s in E['scenes'] for x in s['say']]; iv=sum(x[1]-x[0] for x in R if len(x)>3); t=sum(x[1]-x[0] for x in R)-iv
    nm=L[0].split('　')[1]; g,m=re.subn(rf'(?m)^\| {n} {nm}.*$',f'| {n} {nm}（实际配音） | {t/60:.1f} 分 | {iv/60:.1f} 分 | {(d-t-iv)/60:.1f} 分 |',g); assert m==1
    print(n,f'{d//60}:{d%60:02d}',round(t/60,1),round(iv/60,2),all(a[1]<=b[0] for a,b in zip(R,R[1:])),all(a['b']==b['a'] for a,b in zip(E['scenes'],E['scenes'][1:])),[s['name'] for s in E['scenes'] if 'wait' in s])
open('全20集旁白-连读稿.md','w').write(c); open('00-总纲.md','w').write(g)
