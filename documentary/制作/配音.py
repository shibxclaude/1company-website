"""逐句生成旁白并排出时间线。用法：python 配音.py 集号 [--sid 81] [--part 0/2] [--plan]
--part 并行分片只生成语音；--plan 汇总成 work/NN/voice.wav 与 film/epNN.js（画面、字幕都按它对时）。"""
import re, sys, os, glob, json, hashlib, argparse, wave, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
a = argparse.ArgumentParser(); a.add_argument('ep', type=int); a.add_argument('--sid', type=int, default=81)
a.add_argument('--speed', type=float, default=.86); a.add_argument('--part', default=''); a.add_argument('--plan', action='store_true'); a.add_argument('--draft', action='store_true')   # 缺的语音按字数估时
A = a.parse_args(); W = f'work/{A.ep:02d}'; os.makedirs(W + '/tts', exist_ok=True); SR = 24000
D = '零一二三四五六七八九'
def cn(n):                                   # 0–9999 读数
    if n < 10: return D[n]
    if n < 20: return '十' + (D[n % 10] if n % 10 else '')
    s, z = '', False
    for u, w in ((1000, '千'), (100, '百'), (10, '十'), (1, '')):
        q, n = divmod(n, u)
        if q: s += ('零' if z else '') + D[q] + w; z = False
        elif s and n: z = True
    return s
def say(s):                                  # 写法 → 读法
    s = re.sub(r'(\d{4})(?=年|的|，)', lambda m: ''.join(D[int(c)] for c in m[1]), s)
    s = re.sub(r'(10[3479])(?=机|丙|。|，)', lambda m: ''.join('幺' if c == '1' else D[int(c)] for c in m[1]), s)
    s = re.sub(r'\d+', lambda m: cn(int(m[0])) if len(m[0]) < 5 else ''.join(D[int(c)] for c in m[0]), s)
    return s.replace('CN', 'C N').replace('“', '').replace('”', '').replace('《', '').replace('》', '')
def parse():
    f = glob.glob(f'../剧本/第{A.ep:02d}集*.md')[0]; sc = []
    for s in re.split(r'(?m)^### ', open(f).read())[1:]:
        h, _, b = s.partition('\n'); m = re.match(r'\d+ (.+?)\u3000(\d+):(\d+)–(\d+):(\d+)', h)
        L = [[x for x in re.findall(r'[^。？！]+[。？！：”]*', l[2:]) if x.strip()] for l in b.splitlines() if l.startswith('> ') and not l.startswith('> 【')]
        sc.append(dict(name=m[1], a=int(m[2])*60+int(m[3]), b=int(m[4])*60+int(m[5]), lines=L, note='注明' in b))
    return f, sc
def key(s): return f'{W}/tts/' + hashlib.md5(f'{A.sid}|{A.speed}|{say(s)}'.encode()).hexdigest()[:12] + '.wav'
def read(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
def save(p, x):
    with wave.open(p + '.tmp', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1)*32767).astype(np.int16).tobytes())
    os.replace(p + '.tmp', p)
def tts():
    import sherpa_onnx as so
    M = glob.glob(os.path.expanduser('~/.cache/yiling-tts/dl/kokoro*'))[0]
    m = so.OfflineTtsKokoroModelConfig(model=M+'/model.int8.onnx', voices=M+'/voices.bin', tokens=M+'/tokens.txt', data_dir=M+'/espeak-ng-data', dict_dir=M+'/dict', lexicon=M+'/lexicon-us-en.txt,'+M+'/lexicon-zh.txt')
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=m, num_threads=1), max_num_sentences=1))
f, SC = parse(); ALL = [s for c in SC for l in c['lines'] for s in l]
if not A.plan:
    i, n = map(int, (A.part or '0/1').split('/')); todo = [s for s in ALL[i::n] if not os.path.exists(key(s))]; T = tts() if todo else None
    for k, s in enumerate(todo):
        x = np.array(T.generate(say(s), sid=A.sid, speed=A.speed).samples, np.float32)
        nz = np.where(np.abs(x) > .012)[0]; x = x[max(0, nz[0]-600):nz[-1]+1800]
        save(key(s), x/np.sqrt((x**2).mean())*.09); print(f'{k+1}/{len(todo)}', s[:16], flush=True)
    sys.exit()
IN, SENT = 2.6, .42                          # 段首留白、句间停顿（秒）
out, mix = [], np.zeros(int(SR*(SC[-1]['b']+1)), np.float32)
for c in SC:
    V = [[read(key(s)) if not A.draft or os.path.exists(key(s)) else np.zeros(int(SR*(.3+.26*len(s))), np.float32) for s in l] for l in c['lines']]
    talk = sum(len(v)/SR for l in V for v in l) + SENT*sum(len(l)-1 for l in V); L = c['b']-c['a']
    gap = min(6.5, (L - IN - 2.2 - talk)/max(1, len(V)-1)); assert gap > .5, (c['name'], '旁白超时', round(gap, 2))
    t = c['a'] + IN + max(0, (L - IN - 2.2 - talk - gap*(len(V)-1))*.45); rows = []
    for l, vs in zip(c['lines'], V):
        for s, v in zip(l, vs):
            i = int(t*SR); mix[i:i+len(v)] += v; rows.append([round(t, 2), round(t+len(v)/SR, 2), s]); t += len(v)/SR + SENT
        t += gap - SENT
    out.append(dict(name=c['name'], a=c['a'], b=c['b'], note=c['note'], say=rows)); print(f"{c['name']}  {L}s  说话{talk:.0f}s  段间{gap:.1f}s")
save(f'{W}/voice.wav', mix)
open(f'film/ep{A.ep:02d}.js', 'w').write('window.EP=' + json.dumps(dict(n=A.ep, dur=SC[-1]['b'], scenes=out), ensure_ascii=False, separators=(',', ':')) + ';\n')
