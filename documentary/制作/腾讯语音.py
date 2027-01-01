"""腾讯云语音合成（超自然大模型 2.0）。密钥只从 ~/.config/yiling/tencent.env 读取，不进仓库、不打印。
自测：腾讯语音.py 云大围 输出.wav 文字"""
import json, hmac, hashlib, time, base64, io, wave, os, re, sys, uuid, urllib.request
# 旁白云大围；史本夏本人云大渊；其他受访人物云佳宁
VOICE = {'云大围': 402002, '云佳宁': 403018, '云大渊': 403015}; HOST = 'tts.tencentcloudapi.com'; KEY = os.path.expanduser('~/.config/yiling/tencent.env')
def keys():
    if not os.path.exists(KEY): raise SystemExit('还没有存密钥：请先运行 存密钥.sh')
    d = dict(l.strip().split('=', 1) for l in open(KEY) if '=' in l); return d['ID'], d['KEY']
def cost(s): return sum(2 if '\u4e00' <= c <= '\u9fff' else 1 for c in s)     # 2.0 音色：汉字按 2 个字符计费
def synth(text, voice, speed=0., cred=None):
    """返回 24k 单声道 16 位 PCM 字节"""
    assert len(text) <= 150, '单次最多 150 字'
    sid, sk = cred or keys(); ts = int(time.time()); day = time.strftime('%Y-%m-%d', time.gmtime(ts))
    body = json.dumps(dict(Text=text, SessionId=str(uuid.uuid4()), VoiceType=VOICE[voice], Speed=speed, SampleRate=24000, Codec='wav', ModelType=1, PrimaryLanguage=1), ensure_ascii=False).encode()
    sha = lambda b: hashlib.sha256(b).hexdigest(); mac = lambda k, m: hmac.new(k, m.encode(), hashlib.sha256).digest()
    req = f'POST\n/\n\ncontent-type:application/json\nhost:{HOST}\n\ncontent-type;host\n{sha(body)}'; scope = f'{day}/tts/tc3_request'
    sign = mac(mac(mac(mac(('TC3' + sk).encode(), day), 'tts'), 'tc3_request'), f'TC3-HMAC-SHA256\n{ts}\n{scope}\n{sha(req.encode())}').hex()
    H = {'Content-Type': 'application/json', 'Host': HOST, 'X-TC-Action': 'TextToVoice', 'X-TC-Version': '2019-08-23', 'X-TC-Timestamp': str(ts),
         'Authorization': f'TC3-HMAC-SHA256 Credential={sid}/{scope}, SignedHeaders=content-type;host, Signature={sign}'}
    for k in range(4):
        try: r = json.load(urllib.request.urlopen(urllib.request.Request(f'https://{HOST}', body, H), timeout=60))['Response']
        except OSError as e:
            if k == 3: raise SystemExit(f'网络错误：{e}')
            time.sleep(2 ** k); continue
        if 'Error' not in r:
            with wave.open(io.BytesIO(base64.b64decode(r['Audio']))) as w: assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (24000, 1, 2), '音频格式不符'; return w.readframes(w.getnframes())
        c = r['Error']['Code']
        if k < 3 and ('LimitExceeded' in c or c.startswith('InternalError')): time.sleep(2 ** k); continue
        raise SystemExit(f"腾讯返回错误 {c}：{r['Error']['Message']}")
if __name__ == '__main__':
    p = synth(sys.argv[3], sys.argv[1])
    with wave.open(sys.argv[2], 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(p)
    print(f'完成 {len(p)/48000:.1f} 秒，计费约 {cost(sys.argv[3])} 字符')
