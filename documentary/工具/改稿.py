# 改稿：在 documentary/ 下 exec 本文件后调用 go(集号, [操作])
#   ('r',旧,新) 替换；('a',锚句,[新段落]) 加在该行后面；('b','### N 场名',新场文字) 插在该场前面。场号自动重排
import glob,re
def go(n,ops):
    p=glob.glob(f'剧本/第{n:02d}集*')[0]; t=open(p).read()
    for k,a,b in ops:
        assert t.count(a)==1,(n,t.count(a),a[:40])
        if k=='r': t=t.replace(a,b)
        elif k=='a': i=t.index('\n',t.index(a)); t=t[:i+1]+''.join('> '+x+'\n' for x in b)+t[i+1:]
        else: i=t.index(a); t=t[:i]+b+t[i:]
    h=iter(range(1,99)); t=re.sub(r'(?m)^### \d+ ',lambda m:f'### {next(h)} ',t); open(p,'w').write(t)
_f=glob.glob('02-*')  # 采访稿不在公开仓库里
if _f: S={k:re.search(rf'\*\*S{k}\*\*（.*?）：“(.*)”\n',open(_f[0]).read())[1] for k in range(1,8)}
