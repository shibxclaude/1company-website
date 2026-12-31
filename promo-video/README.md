# 一零科技宣传片

成片：`out/一零科技宣传片.mp4`（62 秒，1920×1080，2.39:1 画幅，24fps，立体声）

成片由 Git LFS 管理：克隆后若只看到几行文本，执行 `git lfs install && git lfs pull`。

## 重新生成
需要 Linux、g++（OpenMP）、ffmpeg、Google Chrome、Noto Sans CJK 字体。以下命令都在本目录执行。
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
mkdir -p work audio out
# 音频原件不入库，按下列地址下载
curl -L -o audio/trailer.mp3 https://d19p7hqu4j8vx0.cloudfront.net/media/media/data/mp3s/Trailer.mp3
curl -L -o audio/w1800.wav https://bigsoundbank.com/UPLOAD/bwf-en/1800.wav
curl -L -o audio/w1801.wav https://bigsoundbank.com/UPLOAD/bwf-en/1801.wav

.venv/bin/python src/score_edit.py   # 配乐剪辑 + 每帧响度包络
.venv/bin/python src/glyphs.py       # 字幕（改文案在这里）
.venv/bin/python src/logo.py         # 官方 logo
g++ -O3 -march=native -ffast-math -fopenmp -w src/film.cpp -o work/film
rm -f work/seg/*.mkv; ./render.sh    # 只改某一镜时，只删对应分段
.venv/bin/python src/mix.py && ffmpeg -y -i work/mix_raw.wav -af "volume=-1dB,alimiter=limit=0.80:attack=4:release=120:level=false" -ar 48000 -c:a pcm_s24le work/mix.wav
./finish.sh
```
镜头与剪点在 `src/film.cpp` 的 `state()` 和 `T1…T16`，字幕时间在 `titles()`。

## 发布时必须附上的署名（写在视频简介里即可）
> Music: Trailer by Alexander Nakarada (https://creatorchords.com)
> Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0)
> https://creativecommons.org/licenses/by/4.0/ ，已剪辑并与音效混音。

不便署名的场合（如电视广告），需在 https://creatorchords.com/music/trailer/ 购买免署名授权。

其他素材：气流声 whoosh-7/8，Joseph Sardin，BigSoundBank，CC0；低频、上升音、提示音为代码合成；
字体 Noto Sans CJK SC（SIL OFL）；logo 取自官网仓库的官方矢量图。

## 画面与文案说明
城市、海面、数据树均为代码生成的虚构场景，不是实拍，也不是产品界面。
「2015，北京」「国家高新技术企业」及产品名、四层结构均取自官网现有内容。
