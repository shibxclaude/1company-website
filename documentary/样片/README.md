# 《一与零》第 1 集开头样片

成片：`out/一与零-第1集开头-样片.mp4`（2 分 58 秒，1920×1080，30fps，字幕 + 配乐，无旁白）
范围：第 1 集第 1 段“序：两个数字”，加片名与分集标题。

## 重新生成
需要 Google Chrome、ffmpeg、Noto Sans CJK 字体和 cinetic 插件。
```bash
python3 -m venv .venv && .venv/bin/pip install numpy opencv-python-headless playwright pillow
# 配乐下载到 audio/panthalassa.mp3，来源 https://www.nihilore.com/
.venv/bin/python 工具_混音.py          # 配乐剪辑 + 合成音效
rm -rf work/seg && ./渲染.sh           # 两路并行渲染并合成
.venv/bin/python 工具_抽帧.py work/a.jpg 12 40 160   # 只看某几秒的画面
```
画面、字幕及时间都在 `film/film.js`（字幕在 `CAP`）。浏览器直接打开 `film/index.html` 可预览（无声）。

## 发布时必须附上的署名
> Music: Panthalassa by Nihilore (https://www.nihilore.com/)
> Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)，已剪辑并与音效混音。

## 说明
所有画面均为代码生成的图形演示，不是实拍或产品界面。音效由代码合成。公司标志为官网仓库的官方矢量图。
字体 Noto Sans CJK SC（SIL OFL）。
