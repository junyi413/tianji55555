"""神峰通考 · 命书排印器（sf-mingshu）

输入：paipan_sf.py 产出的 pan.json ＋ 一批词（纯正文，Markdown 极简语法）
输出：离线单文件 HTML 命书（宣纸纸墨版式，A4 可打印）

分工铁律：
  · 排盘器只算结构，批词只管断语；本器只排版，不生成、不改写任何断语。
  · 命式、五行、空亡双起、大运表由 json 自动出；断语一律来自批词，缺批词则该节不出现。
  · --lint 只拦"把讲稿搬进命书"的工程痕迹：规则编号、序号路径、置信级、证据等级、
    版本对照、文件路径等。命书是给命主看的，不是给同行看的。

批词写法（只这些）：
    # 题（可省）
    > 小传：一句话（可省）
    ## 日主与月令
    正文段落……
    ### 小节
    - 列表项
    ## 病药
    ……
    ## 大运
    ### 己卯（33–42）
    正文……
    ## 结语
    > 附：说明（可省）

用法：
    python mingshu.py --pan pan.json --prose 批词.md --out 命书.html --lint
"""

import brand_visual
import argparse
import base64
import json
import os
import re
import sys

STEMS = "甲乙丙丁戊己庚辛壬癸"

CSS = """
:root{--paper:#fbf9f3;--ink:#1b1a17;--red:#8c1c13;--line:#c9c1ae;--soft:#efe9db;--gray:#6b6558;}
*{box-sizing:border-box}
html{background:#e8e4da}
body{margin:0;padding:26px 14px 60px;background:#e8e4da;
  font-family:"Songti SC","Book Antiqua","SimSun","Source Han Serif SC",serif;
  color:var(--ink);-webkit-font-smoothing:antialiased}
.sheet{max-width:820px;margin:0 auto;background:var(--paper);padding:52px 58px 44px;
  border-left:6px solid var(--red);box-shadow:0 10px 30px rgba(60,50,30,.14)}
h1{font-size:26px;letter-spacing:.22em;text-align:center;margin:0 0 6px;font-weight:600}
.sub{text-align:center;color:var(--gray);font-size:12.5px;letter-spacing:.14em;margin:0 0 22px}
.minggao{border-top:1px solid var(--line);border-bottom:1px solid var(--line);
  padding:16px 0 14px;margin:0 0 26px;text-align:center}
.zao{font-size:15px;letter-spacing:.3em;color:var(--red);margin:0 0 10px}
.pillars{display:flex;justify-content:center;gap:34px;margin:0 0 10px}
.pillars span{font-size:27px;letter-spacing:.1em}
.dayun{font-size:13px;color:var(--gray);letter-spacing:.08em;margin:0}
.dayun b{color:var(--red);font-weight:600}
h2{font-size:17px;margin:34px 0 12px;padding-bottom:7px;border-bottom:1px solid var(--soft);
  letter-spacing:.1em;font-weight:600}
h2::before{content:"";display:inline-block;width:4px;height:15px;background:var(--red);
  margin-right:9px;vertical-align:-2px}
h3{font-size:15px;margin:20px 0 7px;color:var(--red);letter-spacing:.08em;font-weight:600}
p{font-size:15.5px;line-height:1.92;margin:0 0 13px;text-align:justify}
.lead{font-size:15.5px;line-height:1.92;color:#3a362c;margin:0 0 22px;padding-left:14px;
  border-left:2px solid var(--soft)}
ul{margin:0 0 14px;padding-left:20px}
li{font-size:15px;line-height:1.86;margin:0 0 5px}
table{width:100%;border-collapse:collapse;margin:8px 0 16px;font-size:13.5px}
th,td{border:1px solid var(--line);padding:7px 8px;text-align:center;line-height:1.6}
th{background:var(--soft);font-weight:600;letter-spacing:.06em}
td.k{background:var(--soft);font-weight:600}
.small{font-size:12.5px;color:var(--gray);line-height:1.8;margin:6px 0 14px}
.wx{display:flex;gap:8px;margin:6px 0 16px}
.wx div{flex:1;text-align:center;border:1px solid var(--line);padding:6px 0;font-size:13px}
.wx span{color:var(--red);font-weight:600}
.now{color:var(--red);font-weight:600}
.kong td{text-align:left;font-size:13.5px}
.kong .no{color:var(--gray)}
.q{border-left:3px solid var(--soft);padding:2px 0 2px 14px;color:#3a362c;font-size:14.5px;
  line-height:1.86;margin:0 0 12px}
footer{margin-top:38px;padding-top:14px;border-top:1px solid var(--line);text-align:center;
  color:var(--gray);font-size:12.5px;letter-spacing:.2em}
.promo{margin:30px 0 0;padding-top:24px;border-top:1px solid var(--soft);page-break-inside:avoid;page-break-before:always}
.promo .ptitle{text-align:center;color:var(--red);font-size:12.5px;letter-spacing:.42em;
  margin:0 0 16px;font-weight:600}
.promo p{font-size:14.5px;line-height:1.95;color:#3a362c;text-align:justify;margin:0 0 12px}
.promo .pqr{margin:18px 0 8px;text-align:center}
.promo img{width:172px;height:172px;border:1px solid var(--line);padding:7px;background:#fff}
.promo .pcap{text-align:center;font-size:11.5px;color:var(--gray);letter-spacing:.24em;
  margin:0 0 20px}
.promo .plink{text-align:center;margin:22px 0 0}
.promo a{display:inline-block;background:var(--red);color:#fff;text-decoration:none;
  font-size:15px;letter-spacing:.14em;padding:12px 30px;border-radius:3px;
  box-shadow:0 2px 0 rgba(90,20,15,.28);-webkit-print-color-adjust:exact;
  print-color-adjust:exact}
.promo a:hover{background:#751410}
@media print{.promo a{background:var(--red) !important;color:#fff !important}}
.promo .pnote{font-size:12px;color:var(--gray);line-height:1.8;text-align:center;margin:14px 0 0}
@media print{html,body{background:#fff}body{padding:0}
 .sheet{box-shadow:none;max-width:none;padding:22mm 18mm}
 .promo{page-break-before:auto}
 @page{size:A4;margin:0}}
"""

# ——— 卷末推广块（命书正文之后、纸外的一页）———
# 只谈"这本书讲到哪儿、讲不到哪儿"，不夸口、不催单；话术须过 --lint，不得带工程词。
CANGPAN_URL = "https://tianji55555.cc.cd"
QR_DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "..", "assets", "appreciation.jpg")

PROMO_LEAD = [
    "这册命书写到此处收笔。纸上定的是架子：哪一步当收，哪一步可发，父母之力在哪一处，"
    "夫妻之气在哪一处犯拗。写成字的好处是不走样，坏处也在这里——字是死的，人是活的。",
    "若这几页替你把心里一个结解开了，有心请神机·主理人喝杯茶，扫下面的码即可。茶钱随意，"
    "一文不给也照旧看命，这话先说在明处。",
]

PROMO_BRIDGE = [
    "只是这一册终究只到「结构」。同是一副八字，行到哪一步运、遇见哪一个人、"
    "哪一年开口、哪一年闭口，一层比一层细，一册书的地界装不下。",
    "一卦天机以十卷的篇幅拆一造，自命局、格局、病药，一路推到六亲、性情、疾厄与逐年应期，"
    "一卷说透一件事，读完能照着自己那副盘走。眼下正招一百名体验官，名额是一百，满了即止。",
]

PROMO_CTA = "一卦天机 · 招募一百名体验官"

PROMO_NOTE = "微信内长按识别，或点开上方链接。命书只报结构，不断死生；运在人走，不在纸上。"


def qr_data_uri(path):
    """把赞赏码读成 data URI，命书仍是单文件、可断网打开。"""
    if not path or not os.path.isfile(path):
        return ""
    with open(path, "rb") as f:
        raw = f.read()
    if len(raw) > 900 * 1024:
        return ""
    ext = os.path.splitext(path)[1].lower()
    mime = "image/png" if ext == ".png" else "image/jpeg"
    return "data:%s;base64,%s" % (mime, base64.b64encode(raw).decode("ascii"))


def promo_block(qr_path=None):
    """卷末：一句承接、赞赏码、一卦天机入口。素材缺图时降级为纯文字，不出空格子。"""
    uri = qr_data_uri(qr_path or QR_DEFAULT)
    buf = ['<section class="promo"><p class="ptitle">纸外一言</p>']
    buf += ["<p>%s</p>" % _esc(t) for t in PROMO_LEAD]
    if uri:
        buf.append('<p class="pqr"><img src="%s" alt="赞赏码"></p>' % uri)
        buf.append('<p class="pcap">扫码请茶</p>')
    buf += ["<p>%s</p>" % _esc(t) for t in PROMO_BRIDGE]
    buf.append('<p class="plink"><a href="%s">%s</a></p>' % (CANGPAN_URL, _esc(PROMO_CTA)))
    buf.append('<p class="pnote">%s</p>' % _esc(PROMO_NOTE))
    buf.append("</section>")
    return "".join(buf)


# 命书里不该出现的东西：讲稿、工程、内部口径
FORBID = [
    (r"【\d+】", "篇号"),
    (r"SF-\d", "规则编号"),
    (r"\bR-0\d\b", "回归用例号"),
    (r"序\s*[1-6]", "取格优先级序号"),
    (r"E[1-6][_－-]?", "证据等级"),
    (r"\bb[1-3]\b", "置信标"),
    (r"置信", "置信级"),
    (r"AIGC|ProduceID|PropagateID|ReservedCode|ContentProducer", "生成标识串"),
    (r"规则集|规则库|规则条目", "规则集口吻"),
    (r"SKILL|skill|\.py\b|\.json\b|\.md\b", "文件痕迹"),
    (r"TODO|待批|占位|待定稿", "未完成标"),
    (r"版本对照|校勘|底本|篇号|清单\.md", "校勘口吻"),
    (r"证据|校验|自检|工具表|模板|字数", "工程口吻"),
    (r"本包|本技能|本文件|口径说明", "元话术"),
    (r"★|☆", "星级"),
    (r"\*\*|##", "未解析的标记"),
]


def _esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _inline(s):
    s = _esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return s


AIGC_KEYS = ("AIGC:", "Label:", "ContentProducer:", "ProduceID:",
             "ReservedCode1:", "ReservedCode2:", "ContentPropagator:", "PropagateID:")


def drop_aigc(md):
    """剔掉批词头部的 AIGC 生成标识块与其外围分隔线——那串东西不进命书。"""
    out, skip = [], False
    for raw in md.split("\n"):
        t = raw.strip()
        if t.startswith(AIGC_KEYS):
            skip = True
            continue
        if skip and (t == "" or t == "---"):
            if t == "---":
                skip = False
            continue
        skip = False
        if re.fullmatch(r"[-*_]{3,}", t):
            continue
        out.append(raw)
    return "\n".join(out)


def parse_prose(md):
    """拆成 [(level, title, [ ('p'|'li'|'q', text), ... ])]"""
    md = drop_aigc(md)
    out = []
    cur = None
    title = ""
    lead = []
    for raw in md.split("\n"):
        line = raw.rstrip()
        if not line.strip():
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            lvl, txt = len(m.group(1)), m.group(2).strip()
            if lvl == 1:
                title = txt
                continue
            cur = {"level": lvl, "title": txt, "items": []}
            out.append(cur)
            continue
        if line.startswith(">"):
            txt = line.lstrip("> ").strip()
            if cur is None:
                lead.append(txt)
            elif cur["level"] == 2 and not cur["items"]:
                cur["items"].append(("q", txt))
            else:
                cur["items"].append(("q", txt))
            continue
        if re.match(r"^[-*]\s+", line):
            txt = re.sub(r"^[-*]\s+", "", line).strip()
            if cur is None:
                continue
            cur["items"].append(("li", txt))
            continue
        if cur is None:
            lead.append(line.strip())
        else:
            cur["items"].append(("p", line.strip()))
    secs = [s for s in out if s["level"] == 2]
    subs = {}
    last = None
    for s in out:
        if s["level"] == 2:
            last = s["title"]
            subs[last] = []
        elif s["level"] == 3 and last:
            subs[last].append([s["title"], s["items"]])
    return title, lead, secs, subs


def _items_html(items):
    buf = []
    run = None
    for kind, txt in items:
        if kind == "p":
            if run == "ul":
                buf.append("</ul>")
                run = None
            buf.append("<p>%s</p>" % _inline(txt))
        elif kind == "li":
            if run != "ul":
                buf.append("<ul>")
                run = "ul"
            buf.append("<li>%s</li>" % _inline(txt))
        else:
            if run == "ul":
                buf.append("</ul>")
                run = None
            buf.append('<p class="q">%s</p>' % _inline(txt))
    if run == "ul":
        buf.append("</ul>")
    return "\n".join(buf)


def minggao(a):
    gender = a["input"]["gender"]
    be = "乾造" if gender == "男" else "坤造"
    ps = a["pillars"]
    rows = a.get("dayun_rows") or []
    dy = "　".join(
        ("<b>%s</b>" % r["gz"] if r.get("now") else r["gz"]) for r in rows)
    meta = []
    by = a["input"].get("birth_year")
    if by:
        meta.append("%d 年生" % by)
    st = a.get("start") or {}
    if st.get("交运虚岁"):
        meta.append("交运虚岁 %d" % st["交运虚岁"])
    line = "　·　".join(meta)
    return ('<div class="minggao">'
            '<p class="zao">%s%s</p>'
            '<p class="pillars">%s</p>'
            '<p class="dayun">%s</p></div>') % (
        be, ("　" + line if line else ""),
        "".join("<span>%s</span>" % p for p in ps),
        dy if dy else "大运未列")


def keystone(a):
    det = a["detail"]
    th = "<tr><th>柱</th><th>干支</th><th>天干十神</th><th>藏干·十神</th><th>纳音</th><th>本柱旬空</th></tr>"
    trs = []
    for d in det:
        cang = "　".join("%s（%s）" % (c["gan"], c["ss"]) for c in d["cang"]) or "—"
        ss = d["stem_ss"] if d["stem_ss"] != "日主" else "<b>日主</b>"
        trs.append("<tr><td class=\"k\">%s</td><td><b>%s</b></td><td>%s</td><td>%s</td>"
                   "<td>%s</td><td>%s</td></tr>" % (
                       d["pos"], d["gz"], ss, cang, d["nayin"], "".join(d["kong"])))
    wx = a.get("wuxing") or {}
    wxb = ""
    if wx:
        cells = "".join("<div>%s　<span>%d</span></div>" % (k, wx[k]) for k in "木火土金水")
        miss = a.get("missing") or []
        note = ("<p class=\"small\">五行俱全</p>" if not miss
                else "<p class=\"small\">缺 %s</p>" % "、".join(miss))
        wxb = '<div class="wx">%s</div>%s' % (cells, note)
    rel = a.get("relations") or []
    relb = ""
    if rel:
        seg = "　·　".join("%s %s（%s）" % (r["类"], r["字"], "/".join(r["位"])) for r in rel)
        relb = '<p class="small">四支关系：%s</p>' % _esc(seg)
    yl = a.get("yueling") or {}
    ylb = ""
    if yl:
        ylb = '<p class="small">月令 %s，本气 %s（%s）</p>' % (
            yl.get("支"), yl.get("本气"), yl.get("本气十神"))
    return '<h2>命式</h2><table>%s%s</table>%s%s%s' % (th, "".join(trs), ylb, wxb, relb)


def kongqi(a):
    gs = a.get("kong_qi") or []
    if not gs:
        return ""
    rows = []
    for g in gs:
        if g.get("落"):
            luo = "、".join("%s（%s支）" % (x["支"], x["位"]) for x in g["落"])
        else:
            luo = '<span class="no">原局无此二支，运至方应</span>'
        rows.append("<tr><td class=\"k\">%s</td><td>%s旬</td><td>%s</td><td>%s</td></tr>" % (
            g["标题"], g["旬"], "".join(g["空"]), luo))
    return ('<h2>空亡双起</h2><table class="kong">'
            '<tr><th>起法</th><th>旬</th><th>所空</th><th>落点</th></tr>%s</table>'
            % "".join(rows))


def dayun_table(a):
    rows = a.get("dayun_rows") or []
    if not rows:
        return ""
    th = "<tr><th>大运</th><th>虚岁</th><th>公元</th></tr>"
    trs = []
    for r in rows:
        cls = ' class="now"' if r.get("now") else ""
        tag = "　今" if r.get("now") else ""
        trs.append("<tr%s><td%s>%s</td><td>%s–%s</td><td>%s–%s</td></tr>" % (
            "", cls, r["gz"] + tag,
            r.get("xu1", ""), r.get("xu2", ""), r.get("y1", ""), r.get("y2", "")))
    return "<table>%s%s</table>" % (th, "".join(trs))


def build_html(a, prose_md, title_default="命书", promo=None):
    title, lead, secs, subs = parse_prose(prose_md)
    body = [minggao(a), keystone(a), kongqi(a)]
    for s in secs:
        t = s["title"]
        body.append('<h2>%s</h2>' % _esc(t))
        body.append(_items_html(s["items"]))
        for name, items in subs.get(t, []):
            body.append('<h3>%s</h3>' % _esc(name))
            body.append(_items_html(items))
        if "大运" in t:
            body.append(dayun_table(a))
    head_title = title or title_default
    ps = " ".join(a["pillars"])
    promo = promo_block() if promo is None else promo
    return brand_visual.apply(("<!doctype html>\n<html lang=\"zh-Hans\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>%s · %s</title><style>%s</style></head><body><div class=\"sheet\">"
            "<h1>%s</h1><p class=\"sub\">%s</p>%s%s<footer>命书终</footer>%s"
            "</div></body></html>") % (
        _esc(head_title), ps, CSS, _esc(head_title), _esc(ps),
        _items_html([("q", x) for x in lead]) if lead else "",
        "\n".join(x for x in body if x), promo))


def lint(a, prose_md, html):
    """检查命书里是否有讲稿与工程痕迹。只看正文。"""
    txt = re.sub(r"<style.*?</style>", "", html, flags=re.S)
    txt = re.sub(r"<[^>]+>", "\n", txt)
    hits = []
    seen = set()
    for pat, why in FORBID:
        for m in re.finditer(pat, txt):
            line = txt[:m.start()].count("\n") + 1
            key = (why, m.group(0))
            if key in seen:
                continue
            seen.add(key)
            ctx = txt[max(0, m.start() - 22):m.end() + 22].replace("\n", " ")
            hits.append("第 %d 行　%s（%s）　…%s…" % (line, m.group(0), why, ctx))
    # 批词侧检查：是否把七栏当编号清单硬抄
    for bad in ("格局栏", "病药栏", "六亲性情栏", "运岁栏", "神煞与空亡栏", "口径栏"):
        if bad in prose_md:
            hits.append("批词仍用栏名（%s），应改自然标题" % bad)
    return hits


def main():
    ap = argparse.ArgumentParser(description="神峰通考·命书排印（只排版，不写断语）")
    ap.add_argument("--pan", required=True, help="paipan_sf.py 产出的 json")
    ap.add_argument("--prose", required=True, help="批词 Markdown")
    ap.add_argument("--out", required=True, help="输出 html 路径")
    ap.add_argument("--title", default="命书")
    ap.add_argument("--lint", action="store_true", help="出稿前查工程痕迹")
    ap.add_argument("--qr", default=None,
                    help="赞赏码图片路径，缺省取包内 assets/appreciation.jpg")
    ap.add_argument("--no-promo", action="store_true", help="卷末不带纸外一页（不赞赏、不引荐）")
    a = ap.parse_args()
    pan = json.load(open(a.pan, encoding="utf-8"))
    if pan.get("error"):
        print("排盘失败：%s" % pan["error"])
        sys.exit(2)
    prose = open(a.prose, encoding="utf-8").read()
    promo = "" if a.no_promo else promo_block(a.qr)
    html = build_html(pan, prose, a.title, promo)
    hits = lint(pan, prose, html)
    if hits:
        print("查稿：%d 处须改" % len(hits))
        for h in hits:
            print("  " + h)
    if a.lint and hits:
        sys.exit(1)
    d = os.path.dirname(os.path.abspath(a.out))
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(html)
    print("已写出：%s（%d 字节）" % (a.out, len(html.encode("utf-8"))))
    if a.no_promo:
        print("卷末：未带纸外一页")
    else:
        print("卷末：纸外一页已带%s" % ("（赞赏码已内嵌）" if qr_data_uri(a.qr or QR_DEFAULT) else "（无赞赏码图，仅文字）"))


if __name__ == "__main__":
    main()

