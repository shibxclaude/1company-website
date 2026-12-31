"""把配音转回文字，与读稿逐句比对，列出可疑的句子。用法：查音.py 集号 [--sid 58] [--part 0/2]"""
import sys,re,glob,os,difflib,numpy as np
import importlib.util
argv=sys.argv; sys.argv=[argv[0]]+argv[1:]+['--plan']
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'配音.py')).read(); src=src[:src.index('f, SC = parse()')]
exec(compile(src.replace("a.add_argument('--part', default='')","a.add_argument('--part', default='0/1')"),'配音','exec'))
import sherpa_onnx as so
M=glob.glob(os.path.expanduser('~/.cache/yiling-tts/dl/*paraformer*'))[0]
R=so.OfflineRecognizer.from_paraformer(paraformer=M+'/model.int8.onnx',tokens=M+'/tokens.txt',num_threads=1)
N=dict(zip('0123456789','零一二三四五六七八九')); C=lambda s:re.sub('[^\u4e00-\u9fff]','',''.join(N.get(c,c) for c in s)).replace('幺','一').replace('两','二')
f,SC=parse(); S=[s for c in SC for l in c['lines'] for s in l]; i,n=map(int,A.part.split('/')); bad=tot=err=0
from pypinyin import lazy_pinyin
for s in S[i::n]:
    if not os.path.exists(key(s)): print('缺',s); continue
    x=read(key(s)); st=R.create_stream(); st.accept_waveform(SR,x); R.decode_stream(st); h=C(st.result.text); w=C(say(s)); tot+=len(w)
    a,b=lazy_pinyin(w),lazy_pinyin(h); m=sum(k.size for k in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks()); e=len(a)-m; err+=e
    if e>max(1,len(a)*.08): bad+=1; print(f'✗{e}/{len(a)} 稿:{w}\n      听:{h}')
print(f'{tot}字 同音不符{err} 可疑{bad}句')
