"""逐句生成旁白并排出时间线。用法：python 配音.py 集号 [--sid 81] [--part 0/2] [--plan]
--part 并行分片只生成语音；--plan 汇总成 work/NN/voice.wav 与 film/epNN.js（画面、字幕都按它对时）。"""
import re, sys, os, glob, json, hashlib, argparse, wave, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
a = argparse.ArgumentParser(); a.add_argument('ep', type=int); a.add_argument('--sid', type=int, default=81)
a.add_argument('--speed', type=float, default=.86); a.add_argument('--voice', default='', help='腾讯音色：云大围 / 云佳宁；不填用本机配音'); a.add_argument('--vspeed', type=float, default=-.6, help='腾讯语速：0 为原速，-1 为 0.8 倍'); a.add_argument('--scenes', type=int, default=0, help='只做前几场（试音）'); a.add_argument('--only', default='', help='只做这几场，场名用逗号隔开'); a.add_argument('--part', default=''); a.add_argument('--plan', action='store_true'); a.add_argument('--fit', type=int, default=0, help='按真实配音长度重分各场时长，总长为所给秒数，并写回剧本'); a.add_argument('--draft', action='store_true')   # 缺的语音按字数估时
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
class Line(list): who = ''; hold = 0          # 一段话；who 为采访音色，hold 为采访未定稿时预留的秒数
def lines(b):
    """旁白写作“> 文字”，采访定稿写作“> 〔史本夏〕文字”（云大渊）或“> 〔角色名〕文字”（云佳宁）；未定稿的【采访】行按“预留 N 秒”空出"""
    o = []
    for l in b.splitlines():
        if m := re.match(r'【采访】.*预留 (?:(\d+) 分)? ?(?:(\d+) 秒)?', l): x = Line(); x.hold = int(m[1] or 0)*60 + int(m[2] or 0); o.append(x)
        elif l.startswith('> ') and not l.startswith('> 【'):
            m = re.match(r'> (?:〔(.+?)〕)?(.*)', l); x = Line(s for s in re.findall(r'[^。？！]+[。？！：”]*', m[2]) if s.strip()); x.who = m[1] and ('云大渊' if m[1] == '史本夏' else '云佳宁') or ''; o.append(x)
    return o
def parse():
    f = glob.glob(f'../剧本/第{A.ep:02d}集*.md')[0]; sc = []
    for s in re.split(r'(?m)^### ', open(f).read())[1:]:
        h, _, b = s.partition('\n'); m = re.match(r'\d+ (.+?)\u3000(\d+):(\d+)–(\d+):(\d+)', h)
        L = lines(b)
        sc.append(dict(name=m[1], a=int(m[2])*60+int(m[3]), b=int(m[4])*60+int(m[5]), lines=L, note='注明' in b, tight='【时长】' in b))
    return f, sc
def key(s, who=''):
    V = who or A.voice; return f'{W}/tts/' + hashlib.md5((f'{V}|{A.vspeed}|{say(s)}' if V else f'{A.sid}|{A.speed}|{say(s)}').encode()).hexdigest()[:12] + '.wav'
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
f, SC = parse(); SC = SC[:A.scenes or None]
def units(c, l):
    """一次合成多少：腾讯音色整段一口气念（每次不超过 150 字），语气才连贯；固定时长的片头沿用逐句"""
    if not A.voice or c['tight']: return [[s] for s in l]
    o = []
    for s in l:
        if o and len(say(''.join(o[-1]) + s)) <= 145: o[-1].append(s)
        else: o.append([s])
    return o
def cuts(x, ss):
    """整段配音里各句的起止（采样点）：按字数估位置，再落到附近最长的停顿"""
    w = np.cumsum([len(s) for s in ss])/sum(len(s) for s in ss); h = SR//100; q = np.sqrt(np.add.reduceat(x**2, np.arange(0, len(x), h))/h) < .006
    R, i = [], 0
    while i < len(q):
        j = i
        while j < len(q) and q[j] == q[i]: j += 1
        if q[i] and j - i >= 12: R.append((i, j))
        i = j
    o, a0 = [], 0
    for p in w[:-1]:
        c = p*len(q); z = [r for r in R if r[0]*h > a0]; assert z, '找不到句间停顿：' + ss[0][:12]
        r = max(z, key=lambda r: min(r[1]-r[0], 70) - abs((r[0]+r[1])/2 - c)*.35); o.append((a0, r[0]*h)); a0 = r[1]*h
    return o + [(a0, len(x))]
ALL = [(''.join(u), l.who) for c in SC if not A.only or c['name'] in A.only.split(',') for l in c['lines'] for u in units(c, l)]
if not A.plan:
    i, n = map(int, (A.part or '0/1').split('/')); todo = [s for s in ALL[i::n] if not os.path.exists(key(*s))]; T = None if A.voice or not todo else tts()
    if A.voice and todo: import 腾讯语音 as tx; tx.keys(); print('本次计费约', sum(tx.cost(say(s)) for s, _ in todo), '字符', flush=True)
    for k, (s, who) in enumerate(todo):
        x = np.frombuffer(tx.synth(say(s), who or A.voice, A.vspeed), np.int16).astype(np.float32)/32768 if A.voice else np.array(T.generate(say(s), sid=A.sid, speed=A.speed).samples, np.float32)
        nz = np.where(np.abs(x) > .012)[0]; x = x[max(0, nz[0]-600):nz[-1]+1800]
        save(key(s, who), x/np.sqrt((x**2).mean())*.09); print(f'{k+1}/{len(todo)}', s[:16], flush=True)
    sys.exit()
IN, SENT = 2.6, .42                          # 段首留白、句间停顿（秒）
def voices(c): return [[np.zeros(l.hold*SR, np.float32)] if l.hold else [read(key(s, l.who)) if not A.draft or os.path.exists(key(s, l.who)) else np.zeros(int(SR*(.3+.26*len(s))), np.float32) for s in map(''.join, units(c, l))] for l in c['lines']]
def length(V): return sum(len(v)/SR for l in V for v in l) + SENT*sum(len(l)-1 for l in V)
if A.fit:
    I = [(length(V), len(V)-1) for V in map(voices, SC)]; loose = [k for k, c in enumerate(SC) if not c['tight']]
    g = (A.fit - sum(c['b']-c['a'] for c in SC if c['tight']) - sum(I[k][0] + IN + 2.2 for k in loose))/sum(I[k][1] for k in loose); assert .6 < g < 3, f'段间停顿 {g:.2f} 秒不合适，请增减内容或总长'
    x, t0 = 0., open(f).read()
    for k, c in enumerate(SC):
        a0 = round(x); x += (c['b']-c['a']) if c['tight'] else I[k][0] + IN + 2.2 + g*I[k][1]; c['a'], c['b'] = a0, round(x)
        t0, m = re.subn(rf'(?m)^(### \d+ {re.escape(c["name"])}\u3000)\S+$', lambda m: f"{m[1]}{c['a']//60:02d}:{c['a']%60:02d}–{c['b']//60:02d}:{c['b']%60:02d}", t0); assert m == 1, c['name']
    open(f, 'w').write(t0); print(f'讲话 {sum(i[0] for i in I)/60:.1f} 分，段间停顿 {g:.2f} 秒')
out, mix = [], np.zeros(int(SR*(SC[-1]['b']+1)), np.float32)
for c in SC:
    V = voices(c); talk = length(V); L = c['b']-c['a']
    gap = min(1.2 if c['tight'] else 6.5, (L - IN - 2.2 - talk)/max(1, len(V)-1)); assert gap > .5, (c['name'], '旁白超时', round(gap, 2))
    t = c['a'] + IN + max(0, (L - IN - 2.2 - talk - gap*(len(V)-1))*.45); rows, wait = [], []
    for l, vs in zip(c['lines'], V):
        if l.hold: wait.append([round(t, 2), round(t+l.hold, 2)]); t += l.hold + SENT
        for ss, v in zip([] if l.hold else units(c, l), vs):
            i = int(t*SR); mix[i:i+len(v)] += v; rows += [[round(t+p/SR, 2), round(t+q/SR, 2), s] + ([l.who] if l.who else []) for s, (p, q) in zip(ss, cuts(v, ss) if v.any() else [(len(v)*k//len(ss), len(v)*(k+1)//len(ss)) for k in range(len(ss))])]; t += len(v)/SR + SENT
        t += gap - SENT
    out.append(dict(name=c['name'], a=c['a'], b=c['b'], note=c['note'], say=rows, **({'wait': wait} if wait else {}))); print(f"{c['name']}  {L}s  说话{talk:.0f}s  段间{gap:.1f}s")
save(f'{W}/voice.wav', mix)
open(f'film/ep{A.ep:02d}.js', 'w').write('window.EP=' + json.dumps(dict(n=A.ep, dur=SC[-1]['b'], scenes=out), ensure_ascii=False, separators=(',', ':')) + ';\n')
