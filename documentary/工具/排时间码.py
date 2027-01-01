"""按旁白字数、采访时长重排每集时间码与序号，并打印统计。用法：python3 工具/排时间码.py
字数只算汉字、字母和数字；标点不计（停顿已含在语速里）。"""
import re, glob, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
RATE, TOTAL = 230, 1200          # 旁白 字/分钟（含句间停顿，按云大围语速 -0.6 实测）；每集秒数
def secs(s):
    n = 0
    for m in re.finditer(r'预留\s*(?:(\d+)\s*分)?(?:钟)?\s*(?:(\d+)\s*秒)?', s):
        n += int(m[1] or 0)*60 + int(m[2] or 0)
    return n
def words(s):
    nar = ''.join(l[2:] for l in s.splitlines() if l.startswith('> ') and not l.startswith('> 【'))
    return len(re.findall(r'[\u4e00-\u9fffA-Za-z0-9〇]', nar))
tc = lambda s: f'{int(s+.5)//60:02d}:{int(s+.5)%60:02d}'
if __name__ == '__main__':
    for f in sorted(glob.glob('剧本/第*.md')):
        head, *sc = re.split(r'(?m)^### ', open(f).read())
        info = [(words(s), words(s)/RATE*60, secs(s)) for s in sc]
        if '【定时】' in head: print(os.path.basename(f)[:-3], ' 已按真实配音排定，跳过'); continue
        TOTAL = int(m[1]) if (m := re.search(r'【总长】(\d+)', head)) else 1200   # 本集总秒数，默认 20 分钟
        talk, itv = sum(i[1] for i in info), sum(i[2] for i in info)
        cap = [int(m[1]) if (m := re.search(r'(?m)^【时长】(\d+)', s)) else 0 for s in sc]   # 【时长】N 秒：固定本段总长
        fix = sum(c - i[1] - i[2] for c, i in zip(cap, info) if c)
        free = TOTAL - talk - itv - fix; sp = sum(i[1] for c, i in zip(cap, info) if not c)
        airs = [free*(.35/cap.count(0) + .65*i[1]/sp) for i in info]   # 留白按旁白长短分，短场不拖沓
        t, out = 0, [head]
        for k, (s, i) in enumerate(zip(sc, info), 1):
            first, _, rest = s.partition('\n')
            name = re.sub(r'^\S+\s+', '', first).split('\u3000')[0].strip()
            assert not cap[k-1] or i[1] + i[2] <= cap[k-1], f'{f} 第{k}段旁白超过固定时长'
            e = t + (cap[k-1] or i[1] + i[2] + airs[k-1])
            out.append(f'### {k} {name}\u3000{tc(t)}–{tc(e)}\n{rest}'); t = e
        open(f, 'w').write(''.join(out))
        print(f'{os.path.basename(f)[:-3]}  {len(sc)}段  旁白{sum(i[0] for i in info)}字/{talk/60:.1f}分  采访{itv/60:.1f}分  画面音乐留白{(TOTAL-talk-itv)/60:.1f}分')
