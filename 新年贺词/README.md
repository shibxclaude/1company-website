# 北京一零科技有限公司 2027 新年贺词

成片：`out/一零科技-2027新年贺词.mp4`（3 分钟，1920×1080，30fps，字幕 + 配乐，无旁白）

- 总经理照片保持原样，只虚化并压暗了背景、缓慢推近；没有用 AI 生成表情、口型或声音。
- 贺词文字在 `film/film.js` 的 `CAP` 中。项目与年份取自官网。
- 重新生成：`抠像.py 照片.jpg film/portrait.png` → `混音.py` → `渲染.sh`（用 `../documentary/样片` 的 Python 环境）。

发布时须附署名：
> Music: Eunoia by Nihilore (https://www.nihilore.com/)，CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)，已剪辑并与音效混音。
