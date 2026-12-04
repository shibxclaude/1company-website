---
version: 1
slug: "src"
primary_target: "src"
related_targets: []
---

# 官网前台 www（全站改版）

Mode: Persuade（首页、解决方案、价格公示）；下单/支付/用户中心等子页面沿用同一世界，按 Operate 克制处理。

Audience: 公安/政务采购与信息化负责人（主）、在线下单的企业客户、合作伙伴/求职者。
Action: 查看方案与价格 → 立即购买，或电话咨询 136 9928 5133。
Proof: 2015–2026 落地项目历程、资质、参与起草技术规范、合作单位。不编造数字与评价。
Constraints: 路由、SEO、预渲染、价格免登录可见、ICP/公安备案页脚不变；只保留 logo。

## Direction contract

THESIS: 把"汇成区域一张网"画成一张线网图：解决方案是线路，服务领域是编号站点，指挥中心是换乘枢纽。拒绝深蓝科技风首屏 + 发光网络 + 卡片网格。

OWN-WORLD: 近白线网图纸底 #F7F7F4，墨黑文字；彩色只属于线路（蓝、红、琥珀、绿、紫、青、棕七条线色，每个方案分得一色）。组件语言：6px 粗实线、白芯圆形站点、换乘站为双环胶囊、方形线路编号牌（L1…）、站名黑体、站台式大字标题撑满版心。按钮为墨黑实色方角，悬停换成 L1 线路蓝；面包屑、下拉菜单、手机菜单、下单进度都画成带站点的线路。

STORY: 访客先看到整张线网，明白一零把分散数据串成一网；顺着线路看到每个方案与价格；在价目表按小数点对齐核对价格；点"立即购买"或拨电话。

FIRST VIEWPORT: 1440 宽：左 5 栏为站台大字标题"让分散的数据，汇成一张网"、一句说明、主按钮"查看方案与价格"+ 次按钮"价格公示"、电话。右 7 栏为整幅 SVG 线网图：主干线卡口→社区→派出所→物联感知→政务数据→指挥中心，各方案线路在指挥中心换乘，线路依次绘出。移动端线网图移到标题下方并横向保持完整。

FORM: 区域线网图（交通线路图语法），grounded list position 5，seed:d79a0aefc3695b47。Raises: 木活字海报→标题撑满版心；贴纸册→服务领域固定编号 01–08；辉光管→价格固定小数位对齐；三浦折→悬停方案时整张线网高亮该线。Signature interaction: 悬停/聚焦方案行，首屏线网中对应线路高亮、其余变淡。Motion: 加载时线路沿路径依次绘出一次；减少动态效果时直接显示终态。

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
