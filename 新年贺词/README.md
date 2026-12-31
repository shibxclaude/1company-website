# 北京一零科技有限公司 2027 新年贺词

成片：`out/一零科技-2027新年贺词.mp4`（3 分钟，1920×1080，30fps，字幕 + 配乐，无旁白）

- 总经理照片保持原样，只虚化并压暗了背景、缓慢推近；没有用 AI 生成表情、口型或声音。
- 贺词文字在 `film/film.js` 的 `CAP` 中。项目与年份取自官网。
- 重新生成：`抠像.py 照片.jpg film/portrait.png` → `混音.py` → `渲染.sh`（用 `../documentary/样片` 的 Python 环境）。

发布时须附署名：
> Music: Eunoia by Nihilore (https://www.nihilore.com/)，CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)，已剪辑并与音效混音。

## 给朋友用的模板

`out/新年贺词模板.html`：单个文件，不含本公司的名称、姓名、照片、标志和业绩。用电脑上的 Chrome 或 Edge 打开，填内容、换照片、导出 MP4，全程不联网。

源文件在 `模板/`：`界面.html`（表单和导出）、`画面.js`（影片）、`mp4-muxer.js`（MIT）。改完运行 `python3 模板/生成.py`。音乐署名已写进片尾，请勿去掉。
