# 神机 SHENJI · 品牌视觉复用说明

> 这份说明记录「神机 SHENJI」命书视觉的**素材、分工、统一文案、接入方法与验收口径**。以后新做命书、新装技能、换新图，照这份照搬即可，不必重新试错。
>
> 定稿：2026-12-28｜适用：盲派总控 `ps-zonglun`、神峰通考、陆氏八字分析、铁板神数、三派合参（含可上传 zip 包）

---

## 一、一眼看懂：要复用的是哪三样东西

| 类别 | 位置 | 作用 |
|---|---|---|
| **Web 压缩图（5 张）** | `<技能根>/assets/brand/*.jpg` | 真正嵌进命书的内嵌素材，单文件自包含 |
| **注入模块（1 个）** | `<工具目录>/brand_visual.py` | 自动把图转成 base64，插进页眉与推广块 |
| **一行调用** | 各排印器输出 HTML 的 `return` / `f.write` 处 | 触发注入，指定用哪张页眉 |

原始 PNG 大图另存于 `/workspace/神机IP素材/`（5 张，共约 22.3 MB），**只作母版留档，不直接内嵌**；真正用的是同目录下 `web/` 的 5 张 JPEG（共约 781 KB）。

目录形如：

```
<技能根>/
├── assets/brand/
│   ├── banner_gold.jpg      # 页眉主图（第 4 张）
│   ├── banner_bagua.jpg     # 长报告页眉（第 5 张）
│   ├── banner_black.jpg     # 推广横幅（第 1 张）
│   ├── square_gold.jpg      # 收束观象图（第 3 张）
│   └── portrait_gold.jpg    # 竖版形象卡（第 2 张）
└── tools/ 或 scripts/
    ├── brand_visual.py
    └── mingshu.py           # 调用 brand_visual.apply(...)
```

> **关键**：`brand_visual.py` 用 `Path(__file__).resolve().parents[1] / "assets" / "brand"` 定位素材。所以**必须把 `assets/brand/` 和 `brand_visual.py` 一起拷走**；缺图时模块会静默回退、不报错，命书就「没换装」了。

---

## 二、五张图的选型与分工

### 原图 → Web 图映射

| 编号 | 原始 PNG（`/workspace/神机IP素材/`） | 原始尺寸 / 比例 | Web JPEG（`/workspace/神机IP素材/web/`） | 压缩后尺寸 | 体积 | MD5 前 12 位 |
|---|---|---|---|---|---|---|
| 第 1 张 | `01_横幅_黑字神机.png` | 2354×1002 · 2.35:1 | `banner_black.jpg` | 1400×596 | 147.5 KB | `d047bc6499ae` |
| 第 2 张 | `02_竖版_金字神机.png` | 1024×1819 · 0.56:1 | `portrait_gold.jpg` | 788×1400 | 185.0 KB | `ed8ed3fa7422` |
| 第 3 张 | `03_竖幅_八卦金字.png` | 1820×1024 · 1.78:1 | `square_gold.jpg` | 1400×788 | 192.5 KB | `70bf77df1744` |
| 第 4 张 | `04_横幅_金字神机.png` | 3009×783 · 3.84:1 | `banner_gold.jpg` | 1600×416 | 110.7 KB | `72281d95c456` |
| 第 5 张 | `05_横幅_八卦金字.png` | 2660×886 · 3.00:1 | `banner_bagua.jpg` | 1500×500 | 127.1 KB | `8bb784cfd89d` |

压缩参数统一：`RGB` + `LANCZOS` 缩放 + `JPEG quality=86, optimize=True, progressive=True`。RGBA 转 RGB 是为了兼容所有 HTML 渲染器并压小体积（原图背景为宣纸色，转 RGB 无透明信息损失）。

### 为什么第 4 张最适合做命书页眉

- **比例**：3.84:1 超宽，铺满 A4 式纸面通栏不压正文；第 1 张 2.35:1 太厚会挤掉标题，第 2 张是竖版放不下，第 3 张偏方幅，第 5 张 3.00:1 略厚。
- **色调**：金字与宣纸底色、朱红标题同调；第 1 张黑字对比过强，压正文上方显得凶。
- **意象**：八卦背光比太极更贴「定盘 / 起数」的命书气质。

### 五张的位置分工（不是只贴一张）

| 图 | CSS 类 | 页面位置 | 用途 |
|---|---|---|---|
| 第 4 张 `banner_gold.jpg` | `.brand-head-img` | `<div class="sheet">` 开头，页眉通栏 | **命书主视觉**（默认 `head` 参数） |
| 第 1 张 `banner_black.jpg` | `.promo-banner-img` | `class="promo"` 推广块顶部 | 「命书之外」品牌横幅，黑字对比强、压在推广区正好 |
| 第 3 张 `square_gold.jpg` | `.brand-sq` | 推广块收束条左侧（宽 55%） | 与二维码并排的「观象」收束图 |
| 第 2 张 `portrait_gold.jpg` | `.brand-pt` | 推广块收束条右侧（高 148px，右对齐） | 竖版「神机」IP 立绘 / 形象卡 |
| 第 5 张 `banner_bagua.jpg` | `.brand-head-img` | 三派合参长报告页眉 | 长报告专用题头（`head="banner_bagua.jpg"`） |

> 移动端（`@media(max-width:640px)`）收束条自动换行，方幅改 100% 宽、竖版高 120px 居中，不会挤出屏。

---

## 三、配套统一品牌与推广文案

换图或新做模板时，下面这组配置**必须保持同步**，避免出现新视觉配旧二维码的情况：

| 项 | 定值 |
|---|---|
| 网址 | `https://tianji55555.cc.cd`（已全量替换旧链接 `https://cyber-fortune-27815.app.workbuddy.host/?sharecode=55KSUQ7TI5`） |
| 微信 | `SVIP13419` |
| 公众号 | `神机·SHENJI` |
| 产品名 | `一卦天机`／`一卦天机十卷定命书` |
| 主理人称呼 | `神机·主理人` |
| 赞赏码（**有头像**） | `/workspace/赞赏码.jpg` |
| 微信二维码（**无头像**） | `/workspace/微信二维码.jpg` |
| 必带声明 | 「丑话说在前头——这不是免费算命。…随喜结缘，各凭心意，但求问命者慎之、信者自明。」 |
| 旧词零残留 | `cpms1988`、`盘叔`、`苍盘`、`mp.weixin.qq.com`、`jsdelivr` 一律不得出现（版权溯源说明中的「盘叔」按原样保留） |

两张二维码同样以 `data:image/jpeg;base64,` 内嵌在推广块，与品牌图一起保证 HTML **单文件自包含、离线可看**。

---

## 四、复用方法 A：给新排印器接入（3 步）

以工具目录 `<技能根>/tools/` 为例：

**第 1 步：拷素材与模块**

```bash
cp -r <现有技能>/assets/brand <新技能根>/assets/
cp <现有技能>/tools/brand_visual.py <新技能根>/tools/
```

**第 2 步：在排印器 import**

```python
import brand_visual
```

**第 3 步：在最终 HTML 返回处包一层**

```python
# 原来：
return "\n".join(body)

# 改成（默认第 4 张金字页眉）：
return brand_visual.apply("\n".join(body), head="banner_gold.jpg")

# 长报告用第 5 张八卦宽幅页眉：
return brand_visual.apply("\n".join(body), head="banner_bagua.jpg")
```

若排印器是直接写文件：

```python
f.write(brand_visual.apply(page, head="banner_bagua.jpg"))
```

`apply()` 是**幂等**的：检测到 `class="brand-head"` 就直接返回，重复调用不会贴两套图。素材目录不存在时静默返回原 HTML，不会崩。

### 模块做了什么（`brand_visual.py`）

1. 从 `.sheet` 或 `.page` 的 CSS 里正则取水平内边距 `xpad`，给 `.brand-head` 加 `margin:0 -Npx 24px`，让页眉 banner 与纸面**齐边**；
2. 把 CSS 插到 `</style>` 前；
3. 在 `<div class="sheet">`／`<div class="page">`／`<body>` 后插入 `.brand-head` 通栏页眉，并给容器补 `with-brand` 类（清掉上内边距）；
4. 若存在 `class="promo"`，在其顶部插 `.promo-banner`（第 1 张），并在 `<p class="disc">` 之前插 `.brand-strip`（第 3 张＋第 2 张）；无 `disc` 锚点时退到推广块第一个 `</div>` 前；
5. 全部图片读本地文件后 base64 内嵌，不依赖外链。

---

## 五、复用方法 B：给已生成的 HTML 报告补视觉

一次性注入，不需要改排印器：

```python
import sys, pathlib
sys.path.insert(0, "/root/.codebuddy/skills/ps-zonglun/tools")
import brand_visual

brand_visual.BRAND_DIR = pathlib.Path("/workspace/神机IP素材/web")
p = pathlib.Path("/workspace/某份报告.html")
s = p.read_text(encoding="utf-8")
p.write_text(brand_visual.apply(s, head="banner_gold.jpg"), encoding="utf-8")
```

若报告的纸面容器不是 `.sheet`/`.page`（例如圆桌报告用 `<div ... class="paper">`），先手工把页眉插到该容器开头，并补 `.brand-head` 的 CSS，其余照常。已注入过的报告重复跑无副作用。

---

## 六、当前已接入的五个排印器

| 技能 | 文件 | 接入行 | 页眉图 |
|---|---|---|---|
| 盲派总控 `ps-zonglun` | `tools/mingshu.py` | 901 | `banner_gold.jpg` |
| 神峰通考 | `tools/mingshu.py` | 390 | `banner_gold.jpg` |
| 陆氏八字分析 | `tools/mingshu.py` | 1178 | `banner_gold.jpg` |
| 铁板神数 | `scripts/mingshu.py` | 653 | `banner_gold.jpg` |
| 三派合参 | `scripts/compose_report.py` | 215 | `banner_bagua.jpg` |

已注入视觉的 8 份成品报告：`盲派总控命书_乙丑造.html`、`神峰通考命书_乙丑造.html`、`陆氏八字分析_配置验证_乙丑造.html`、`全派别综合评估_乙丑造.html`、`三派合参_综合命理分析报告_乙丑造.html`、`三派合参_整合skill验证.html`、`问事卦断_2500美金项目_乙丑造.html`、`八字圆桌合参_最终定盘报告.html`。

可上传包：`/workspace/命理三派合参-skill包.zip`（89 条目、约 3.59 MB），含三套 `brand_visual.py` 与 15 个品牌 JPG，解压后不依赖全局技能目录即可出图。

---

## 七、改版与换图指南

| 想改什么 | 怎么改 |
|---|---|
| **换页眉主图** | 替换 `assets/brand/banner_gold.jpg`（保持超宽 3.8:1 左右、RGB JPEG）；或调用时改 `head="banner_bagua.jpg"` |
| **换推广横幅 / 收束图 / 形象卡** | 分别替换 `banner_black.jpg`、`square_gold.jpg`、`portrait_gold.jpg`，文件名不变则无需改代码 |
| **新增一张图** | 先放进 `assets/brand/`，在 `brand_visual.py` 里加一个 `_img("新名.jpg", "类名", "alt")` 并追加到对应 HTML 片段 |
| **调尺寸/间距** | 只改 `brand_visual.py` 顶部 `CSS` 常量：`.brand-pt` 控竖版高、`.brand-sq` 控方幅宽、`.brand-strip` 控间距 |
| **换二维码** | 替换各排印器引用的二维码源（`赞赏码.jpg`＝有头像、`微信二维码.jpg`＝无头像），重排即自动内嵌新图 |
| **换推广网址/微信** | 全文替换统一配置表里的旧值，技能目录、工作区报告、zip 包三处都要同步，然后跑验收 |

---

## 八、验收清单（每次改完照跑）

```bash
# 1. 语法编译
python3.11 -m py_compile <技能根>/tools/*.py

# 2. 内嵌图 MD5 与压缩源逐一比对
python3.11 - <<'PY'
import re, base64, hashlib, pathlib
s = pathlib.Path("/workspace/某份报告.html").read_text(encoding="utf-8")
imgs = [hashlib.md5(base64.b64decode(b)).hexdigest()
        for b in re.findall(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", s)]
src = {hashlib.md5(f.read_bytes()).hexdigest(): f.name
       for f in pathlib.Path("/workspace/神机IP素材/web").glob("*.jpg")}
print("品牌图:", [src[m] for m in imgs if m in src])
print("div 闭合:", len(re.findall(r"<div\b", s)) == len(re.findall(r"</div>", s)))
PY

# 3. 旧推广词与旧链接扫描（应为 0）
grep -rn -E 'cpms1988|盘叔|苍盘|mp\.weixin\.qq\.com|jsdelivr|cyber-fortune-27815' /root/.codebuddy/skills

# 4. zip 包完整性
unzip -t "/workspace/命理三派合参-skill包.zip" | tail -2
```

合格标准：

- **标准新排命书**含 **1 张页眉图 + 1 张推广横幅 + 2 张收束/形象卡 + 2 张二维码**＝6 处 `data:image/jpeg;base64,`；
- 品牌图 MD5 与 `web/` 压缩源一致，二维码 MD5 与 `/workspace/赞赏码.jpg`、`/workspace/微信二维码.jpg` 一致；若此前经 JPEG 再编码导致 MD5 不同，用像素比对判同图（平均差 < 1、最大差 ≤ 4），或直接把源图原样覆盖回素材目录再重排；
- `<div>`／`<table>` 标签闭合，含 `SVIP13419`、`神机·SHENJI`、`一卦天机`、`这不是免费算命`、`https://tianji55555.cc.cd`；
- 旧链接与旧推广词残留 0；四套排印器实跑均输出 `brand-head-img`、`promo-banner-img`、`brand-sq`、`brand-pt`。

**当前 8 份报告的实测差异**（属排印器槽位与模板差异，不是注入失败）：盲派、陆氏（2026-12-29 已按本说明重排）、全派别综合评估、三派合参两份、问事卦断均为 **6 图**（4 品牌＋赞赏码＋微信二维码，MD5 全匹配源图）；神峰为 **5 图**（4 品牌＋赞赏码），其排印器只设一个 `--qr` 赞赏码槽位、没有微信二维码槽；圆桌报告无推广块，仅补了 1 张页眉图。

> **一次误判记录**：此前按 MD5 精确匹配，把陆氏的微信二维码判成「缺图」。实测该图与 `/workspace/微信二维码.jpg` 尺寸同为 441×444、平均像素差 0.264、最大差 4/255，属同一张图的 JPEG 再编码。已将源图原样覆盖回 `lushi-bazi-fenxi/references/assets/wechat_qr.jpg` 并重排，现 MD5 与源一致。以后查图先做像素比对，不要只看 MD5。

---

## 九、已知边界（避免踩坑）

1. **单文件自包含靠 base64**，一份命书带 6 张图约 300–500 KB；不要改成外链，否则离线打不开、也容易被平台拦。
2. **`xpad` 正则只认 `.sheet`/`.page` 的 `padding: 上 左右` 形式**；自定义容器（如 `.paper`）不会自动齐边，需手工注入页眉。
3. **收束条依赖 `class="promo"` 和 `<p class="disc">` 锚点**；若推广块结构大改，要同步调整 `apply()` 的插入位置。
4. **幂等锚点是 `class="brand-head"`**；改造模板时别把这个类名改掉，否则重复注入会叠图。
5. **zip 包内路径**：整合层在 `命理三派合参/` 下，两个原子技能在 `命理三派合参/skills/` 下；补文件时按这个层级放，才能保证 `parents[1]` 找得到 `assets/brand/`。
