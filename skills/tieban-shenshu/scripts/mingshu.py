#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""铁板神数 · 命书排印器（tieshu）：把起数结果排成一本自包含的「纸墨命书」HTML。

**本器只排印，不断命。** 条文、起数、考刻、皇极值卦全部来自 `tieban.py --json`；
本器只负责版面：命盘抬头 → 演算法式起数 → 八大分类条文 → 考刻定分闭环 →
皇极值卦 → 能力边界 → 学习娱乐声明；页尾固定一块推广（赞赏码／神机·主理人微信／
一卦天机），二维码 base64 内嵌，单文件自包含，拷走／离线／转发都能显示。

用法：
    # 0. 只给公历生日时，先用排盘器定四柱（四柱已知可跳过）
    python scripts/paipan.py --date 1984-11-12 --time 14:45 --gender 男 \
        --lon 116.12 --birth-year 1984 --json > pan_paipan.json

    # 1. 起数，出结构化结果
    python scripts/tieban.py --year 甲子 --month 乙亥 --day 庚戌 --hour 癸未 \
        --gender 男 --birth-year 1984 --qiyun 10 --json > pan_tieban.json

    # 2. 排印命书（页尾自动嵌推广块；--no-promo 出白版）
    python scripts/mingshu.py --pan pan_tieban.json --paipan pan_paipan.json \
        --out 命书_甲子乙亥庚戌癸未.html

    # 3.（可选）出完命书后补流年，再并进同一本
    python scripts/tieban.py --year 甲子 --month 乙亥 --day 庚戌 --hour 癸未 \
        --gender 男 --liunian14 --lunar-month 10 --lunar-day 20 --json > ln14.json
    python scripts/mingshu.py --pan pan_tieban.json --paipan pan_paipan.json \
        --liunian14 ln14.json --out 命书_含流年.html

    # 4. 自检
    python scripts/mingshu.py --self-test
"""
import brand_visual
import argparse
import base64
import datetime
import json
import os
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

CN = "〇一二三四五六七八九十"
WEIXIN_ID = "SVIP13419"
CANGPAN_URL = "https://tianji55555.cc.cd"

# 素材随包内置（技能包根目录）。路径相对本文件，别改。
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# 档 2 备用：随包素材缺失时才走远程（国内网络常不可达，故不作首选）
QR_REMOTE = {
    "appreciation.jpg": "/workspace/赞赏码.jpg",
    "wechat_qr.jpg": "/workspace/微信二维码.jpg",
}

# 体积下限：小于这个数多半是坏图或占位符，宁可降级也不出破图
QR_MIN_BYTES = 3072


HTML_CSS = """
  :root{
    --paper:#fbf9f3; --ink:#1b1a17; --ink2:#4a463f; --red:#8c1c13;
    --line:#c9c1ae; --soft:#efe9db;
  }
  *{box-sizing:border-box;}
  body{
    margin:0; padding:0 0 60px;
    background:#e8e4da;
    font-family:"Songti SC","SimSun","Source Han Serif SC","Noto Serif CJK SC",serif;
    color:var(--ink); line-height:1.9; font-size:15.5px;
  }
  .sheet{
    max-width:820px; margin:28px auto; background:var(--paper);
    padding:56px 62px 72px; box-shadow:0 2px 24px rgba(0,0,0,.14);
    border-top:6px solid var(--red);
  }
  header{text-align:center; margin-bottom:8px;}
  .kicker{font-size:12.5px; letter-spacing:.5em; color:var(--red); margin-bottom:18px;}
  h1{font-size:40px; letter-spacing:.18em; margin:0 0 6px; font-weight:600;}
  .minggao{margin:16px 0 4px; text-align:center;}
  table.mg{margin:0 auto; width:auto; border:none; background:none; border-collapse:collapse;}
  table.mg th{border:none; background:none; padding:0 14px 0 0; text-align:right;
    width:3em; font-weight:normal; font-size:12.5px; color:var(--ink2); letter-spacing:.12em;
    white-space:nowrap; vertical-align:middle;}
  table.mg td{border:none; background:none; width:2.5em; text-align:center; padding:1px 0;
    font-size:27px; line-height:1.5; letter-spacing:0; vertical-align:middle;}
  table.mg td.gz{font-weight:600;}
  .mg-yun{font-size:12px; color:var(--ink); letter-spacing:0;
    text-align:center; margin:15px 0 0; word-spacing:0;}
  .mg-yun .yn{display:inline-block; white-space:nowrap; margin:0 .16em;}
  .mg-yun .now{font-style:normal; color:var(--red); font-size:11px;
    vertical-align:super; margin-left:1px; letter-spacing:0;}
  .mg-yun .klab{color:var(--red); letter-spacing:.1em; margin-right:6px;
    white-space:nowrap;}
  .mg-yun b{font-weight:600;}
  .sub{font-size:13px; color:var(--ink2); letter-spacing:.2em;}
  .meta{text-align:center; font-size:13px; color:var(--ink2); margin:10px 0 30px;}
  blockquote{
    margin:0 0 34px; padding:14px 18px; background:#f4efe3;
    border-left:3px solid var(--red); font-size:13.5px; color:var(--ink2);
    line-height:1.85;
  }
  blockquote p{text-indent:0; margin:0 0 6px;}
  blockquote p:last-child{margin-bottom:0;}
  h2{
    font-size:19px; letter-spacing:.14em; margin:46px 0 18px; padding-bottom:8px;
    border-bottom:1px solid var(--line); font-weight:600;
  }
  h2 .no{color:var(--red); margin-right:.6em; font-size:15px;}
  h3{font-size:15.5px; margin:26px 0 8px; letter-spacing:.1em; color:var(--red); font-weight:600;}
  p{margin:0 0 14px; text-align:justify; text-indent:2em;}
  p.flat{text-indent:0;}
  table{width:100%; border-collapse:collapse; margin:18px 0 22px; font-size:13.5px; line-height:1.7;}
  th,td{border:1px solid var(--line); padding:8px 10px; text-align:center;}
  th{background:var(--soft); font-weight:600; letter-spacing:.06em;}
  td.l{text-align:left;}
  .hi{color:var(--red); font-weight:600;}
  .note{font-size:13px; color:var(--ink2);}
  .qnum{font-size:12px; color:var(--red); letter-spacing:.08em; white-space:nowrap;}
  .chain{white-space:pre-wrap; font-size:12.5px; line-height:1.9;
    background:#f7f2e6; border:1px solid var(--line); padding:16px 18px;
    font-family:"Kaiti SC","KaiTi","STKaiti","Songti SC",serif;
    color:var(--ink2); overflow-x:auto; margin:0 0 12px;}
  .art{border:1px solid var(--line); background:#fdfbf5; padding:14px 18px;
    margin:0 0 12px;}
  .art .an{display:block; font-size:14px; color:var(--red); letter-spacing:.12em;
    margin-bottom:4px;}
  .art .at{text-indent:0; margin:0; font-size:15px;}
  .art .an s{text-decoration:none; color:var(--ink2); font-size:12px; margin-left:.6em;}
  footer{margin-top:52px; padding-top:18px; border-top:1px solid var(--line);
    font-size:12.5px; color:var(--ink2); line-height:1.8; text-align:center; letter-spacing:.2em;}
  .promo{margin-top:46px; border:1px solid var(--line); background:#fdf9f0;
    padding:28px 34px 24px; text-align:center;}
  .promo .ptitle{font-size:12px; color:var(--red); letter-spacing:.5em; margin:0 0 18px;}
  .promo p{font-size:13.5px; line-height:2; color:var(--ink); text-align:center; margin:0 0 10px;}
  .promo p.body{text-align:justify; text-indent:2em; font-size:13px; line-height:1.95;}
  .promo a{color:var(--red); text-decoration:none; border-bottom:1px solid rgba(140,28,19,.35);}
  .promo .qrs{display:flex; justify-content:center; align-items:flex-start;
    gap:30px; margin:16px 0 6px; flex-wrap:wrap;}
  .promo figure{margin:0;}
  .promo figure img{display:block; background:#fff; border:1px solid var(--line); padding:7px;}
  .promo figure.wx img{width:116px;}
  .promo figure.pay img{width:152px;}
  .promo figcaption{font-size:11.5px; color:var(--ink2); letter-spacing:.2em; margin-top:8px;}
  .promo .adbox{margin:22px 0 8px; padding:20px 24px 10px; border:1px solid var(--line);
    background:#fff; text-align:left;}
  .promo .adbox h4{font-size:13.5px; color:var(--red); letter-spacing:.2em; font-weight:normal;
    text-align:center; margin:0 0 12px;}
  .promo .adbox p{text-align:left; font-size:13px; line-height:1.95; margin:0 0 10px;
    text-indent:2em;}
  .promo .adbox p.nind{text-indent:0; text-align:center;}
  .promo .adbox .cta{display:inline-block; margin-top:2px; padding:7px 20px;
    border:1px solid var(--red); border-radius:2px; letter-spacing:.14em; font-size:12.5px;}
  .promo .disc{font-size:11.5px; color:var(--ink2); margin-top:10px; letter-spacing:.1em;}
  .tbl{overflow-x:auto;}
  .tbl table.lly td.l{min-width:14em;}
  @media (max-width:720px){
    .sheet{padding:26px 15px 48px; margin:0;}
    .tbl table{font-size:12.5px;}
    table.mg td{font-size:23px; width:2.3em;}
    table.mg th{font-size:11.5px; width:2.8em; padding-right:10px;}
    .promo{padding:20px 16px 16px;}
    .promo .qrs{gap:20px; margin:12px 0 4px;}
    .promo figure.pay img{width:132px;}
    .promo figure.wx img{width:100px;}
    .promo .adbox{padding:15px 15px 8px;}
    .promo p.body, .promo .adbox p{font-size:12.5px; line-height:1.9;}
  }
  @media print{
    body{background:#fff;} .sheet{box-shadow:none; margin:0; max-width:none; padding:22mm 18mm;}
    .tbl{overflow:visible;}
  }
"""


# ---------------- 小工具 ----------------
def _esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _inline(s):
    """行内标记：**粗** → b；==朱红== → span.hi。"""
    s = _esc(s)
    s = s.replace("**", "\x00")
    parts = s.split("\x00")
    out = []
    for i, p in enumerate(parts):
        out.append("<b>%s</b>" % p if i % 2 else p)
    s = "".join(out)
    s = s.replace("==", "\x01")
    parts = s.split("\x01")
    out = []
    for i, p in enumerate(parts):
        out.append('<span class="hi">%s</span>' % p if i % 2 else p)
    return "".join(out)


def cn_num(n):
    if n <= 10:
        return CN[n] if n < 10 else "十"
    if n < 20:
        return "十" + CN[n % 10]
    if n < 100:
        return CN[n // 10] + "十" + (CN[n % 10] if n % 10 else "")
    return str(n)


def cn_year(y):
    d = "〇一二三四五六七八九"
    return "".join(d[int(c)] for c in str(y)) + "年"


def _qr_figure(fname, alt, cls):
    """一档：本地素材 base64 内嵌（单文件自包含，拷走／离线／转发都能显示）；
    二档：远程地址；三档：两者皆无 → 返回空串，由调用方只剩纯文字。"""
    p = os.path.join(ASSETS_DIR, fname)
    if os.path.exists(p) and os.path.getsize(p) >= QR_MIN_BYTES:
        b64 = base64.b64encode(open(p, "rb").read()).decode("ascii")
        return ('<figure class="%s"><img src="data:image/jpeg;base64,%s" alt="%s">'
                '<figcaption>%s</figcaption></figure>' % (cls, b64, alt, alt))
    u = QR_REMOTE.get(fname)
    if u:
        return ('<figure class="%s"><img src="%s" alt="%s" '
                'onerror="this.parentNode.style.display=\'none\'">'
                '<figcaption>%s</figcaption></figure>' % (cls, u, alt, alt))
    return ""


# ---------------- 版面块 ----------------
def _minggao(pan, pai):
    """命稿抬头：乾坤造起头、四柱干支两行横排、大运按起运虚岁横排。"""
    p = pan.get("bazi") or []
    if len(p) < 4:
        return ""
    g = pan.get("gender")
    lab = "乾造" if g == "m" else ("坤造" if g == "f" else "四柱")
    out = ['<div class="minggao">', '<table class="mg">',
           '<tr><th>%s</th>%s</tr>' % (lab, "".join(
               '<td class="gz">%s</td>' % _esc(x[0]) for x in p)),
           '<tr><th></th>%s</tr>' % "".join(
               '<td class="gz">%s</td>' % _esc(x[1]) for x in p),
           '</table>']
    rows = (pai or {}).get("dayun_rows") or []
    if rows:
        seg = []
        for x in rows:
            tag = '<i class="now">今</i>' if x.get("now") else ""
            seg.append('<span class="yn"><b>%02d</b> %s%s</span>'
                       % (x.get("xu1", 0), _esc(x.get("gz", "")), tag))
        out.append('<p class="mg-yun"><span class="klab">大运</span>%s</p>'
                   % "".join(seg))
    out.append("</div>")
    return "\n".join(out)


def _mingpan_table(pan):
    p = pan.get("bazi") or []
    nums = pan.get("nums") or []
    head = "".join("<th>%s柱</th>" % x for x in ("年", "月", "日", "时"))
    gz = "".join("<td><b>%s</b></td>" % _esc(x) for x in p)
    ns = "".join("<td>%s</td>" % n for n in nums)
    rows = ['<table>', '<tr><th>柱位</th>%s</tr>' % head,
            '<tr><th>干支</th>%s</tr>' % gz,
            '<tr><th>太玄配数</th>%s</tr>' % ns, '</table>']
    note = ('<p class="flat">天数 %s（奇数之和）　地数 %s（偶数之和）　'
            '先天本命卦 <b>%s</b>（上%s下%s）　本命密钥 <b>%s</b></p>'
            % (pan.get("tian"), pan.get("di"), _esc(pan.get("benming_gua", "")),
               _esc(pan.get("upper", "")), _esc(pan.get("lower", "")),
               _esc(pan.get("key_str", ""))))
    return "\n".join(rows) + note


def _yansuan_block(pan):
    ys = pan.get("yansuan")
    if not ys:
        return ""
    out = ['<pre class="chain">%s</pre>' % _esc(ys.get("chain", ""))]
    items = []
    for key in ("xian_shi", "hou_shi", "huangji_rows"):
        items += ys.get(key) or []
    if ys.get("rizhu_row"):
        items.append(ys["rizhu_row"])
    if items:
        trs = []
        for it in items:
            txt = it.get("text") or "（库无此号）"
            trs.append('<tr><td>%s</td><td class="qnum">%s</td><td class="l">%s</td></tr>'
                       % (_esc(it.get("式", "")), it.get("n"),
                          _esc(txt) if it.get("hit") else "（库无此号）"))
        out.append('<div class="tbl"><table class="lly">'
                   '<tr><th>取数式</th><th>条文号</th><th>库中原文</th></tr>%s</table></div>'
                   % "".join(trs))
    return "\n".join(out)


def _sections_block(pan):
    out = []
    for s in pan.get("sections") or []:
        out.append('<div class="art"><span class="an">%s<s>条文 %s</s></span>'
                   '<p class="at">%s</p></div>'
                   % (_esc(s.get("name", "")), s.get("n"), _esc(s.get("text", ""))))
    return "\n".join(out)


def _kaoke_block(pan):
    k = pan.get("kaoke")
    if not k:
        return ""
    locked = [x["ke"] for x in k.get("locked_ke") or []]
    lfen = [x["fen"] for x in k.get("locked_fen") or []]
    out = ['<p class="flat">起数基数（天干合化：月千日百时十个）= <b>%s</b>；'
           '时支 <b>%s</b>。</p>' % (k.get("base"), _esc(k.get("hour_zhi", ""))),
           '<h3>八刻定父母弟兄</h3>',
           '<div class="tbl"><table class="lly"><tr><th>刻</th><th>条文号</th>'
           '<th>父母态</th><th>手足</th><th>得爻</th><th>库中原文</th></tr>']
    for x in k.get("ke_articles") or []:
        mark = ' class="hi"' if x["ke"] in locked else ""
        out.append('<tr%s><td>%s%s</td><td class="qnum">%s</td><td>%s</td>'
                   '<td>%s</td><td>%s</td><td class="l">%s</td></tr>'
                   % (mark, x["ke"], "（锁）" if x["ke"] in locked else "",
                      x.get("n"), _esc(x.get("par", "")), _esc(x.get("bro", "")),
                      _esc(x.get("yao", "")), _esc(x.get("text") or "（库无此号）")))
    out.append('</table></div>')
    out.append('<p class="flat"><b>锁刻结论：</b>%s%s</p>'
               % ("多刻并列，需再问 " if k.get("ke_tie") else "",
                  "、".join("%d刻（%s·手足%s）" % (x["ke"], x["par"], x["bro"])
                           for x in k.get("locked_ke") or [])))

    out.append('<h3>十五分定妻子</h3>')
    out.append('<div class="tbl"><table><tr><th>分</th><th>妻态</th><th>子态</th>'
               '<th>夫态</th></tr>')
    for x in k.get("fen_rows") or []:
        mark = ' class="hi"' if x["fen"] in lfen else ""
        out.append('<tr%s><td>%s%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                   % (mark, x["fen"], "（锁）" if x["fen"] in lfen else "",
                      _esc(x.get("qi", "")), _esc(x.get("zi", "")),
                      _esc(x.get("fu", ""))))
    out.append('</table></div>')
    out.append('<p class="flat"><b>锁分结论：</b>%s%s</p>'
               % ("多分并列，需再问 " if k.get("fen_tie") else "",
                  "、".join("%d分（妻=%s·子=%s）" % (x["fen"], x["qi"], x["zi"])
                           for x in k.get("locked_fen") or [])))
    if k.get("ke_tie") or k.get("fen_tie"):
        out.append('<p class="note">刻／分并列即传统考刻的「再问」环节——再补一两个六亲'
                   '细节即可收窄，不强行取并列中的任一刻／分当作唯一。</p>')
    return "\n".join(out)


_YAO = {1: "初", 2: "二", 3: "三", 4: "四", 5: "五", 6: "上"}


def _yiji_block(pan):
    y = pan.get("yiji")
    if not y:
        return ""
    out = ['<p class="flat">〔先天本命卦〕<b>%s</b>（上%s下%s · %s）</p>'
           % (_esc(y.get("benming_gua", "")), _esc(y.get("upper", "")),
              _esc(y.get("lower", "")), _esc(y.get("xiang", "")))]
    yt = y.get("yuantang") or {}
    if yt:
        out.append('<p class="flat">〔六爻〕%s（初爻→上爻）　〔元堂〕%s爻为变爻 —— %s</p>'
                   % (_esc("".join("阳" if v else "阴" for v in yt.get("yao", []))),
                      _YAO.get(yt.get("position"), "?"), _esc(yt.get("case", ""))))
    sy = y.get("shiying") or {}
    if sy:
        out.append('<p class="flat">〔世应〕%s：世居%s爻、应居%s爻　〔后天卦〕<b>%s</b></p>'
                   % (_esc(sy.get("type_name", "")), _YAO.get(sy.get("shi"), "?"),
                      _YAO.get(sy.get("ying"), "?"), _esc(y.get("houtian_gua", ""))))
    nj = y.get("najia") or []
    if nj:
        out.append('<p class="flat">〔纳甲〕%s</p>' % "　".join(
            "%s%s" % (_YAO[i + 1], _esc(v)) for i, v in enumerate(nj)))

    cur = None
    vyy = y.get("value_years") or []
    if vyy:
        cur = vyy[0].get("xusui")
    segs = y.get("segments") or []
    if segs:
        out.append('<h3>值运卦（自元堂起，阳爻九年、阴爻六年）</h3>')
        out.append('<div class="tbl"><table><tr><th>先天/后天</th><th>卦</th>'
                   '<th>爻</th><th>阴阳</th><th>纳甲</th><th>年数</th>'
                   '<th>约岁段</th><th></th></tr>')
        for s in segs:
            now = cur is not None and s["from_age"] <= cur <= s["to_age"]
            out.append('<tr%s><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
                       '<td>%s</td><td>%d</td><td>%d–%d</td><td>%s</td></tr>'
                       % (' class="hi"' if now else "", _esc(s.get("phase", "")),
                          _esc(s.get("gua", "")), _YAO.get(s.get("yao"), "?"),
                          "阳" if s.get("yang") else "阴", _esc(s.get("najia", "")),
                          s.get("years", 0), s.get("from_age", 0), s.get("to_age", 0),
                          "当前" if now else ""))
        out.append('</table></div>')

    if vyy:
        out.append('<h3>值年卦（一年一变）</h3>')
        out.append('<div class="tbl"><table><tr><th>公历年</th><th>干支</th>'
                   '<th>虚岁</th><th>值年卦</th><th>值年爻</th><th>取法</th></tr>')
        for v in vyy:
            out.append('<tr><td>%s</td><td>%s</td><td>%s</td><td><b>%s</b></td>'
                       '<td>%s爻</td><td class="l">%s</td></tr>'
                       % (v.get("year"), _esc(v.get("ganzhi", "")), v.get("xusui"),
                          _esc(v.get("gua", "")), _esc(v.get("yao_name", "")),
                          _esc(v.get("note", ""))))
        out.append('</table></div>')

    mons = y.get("month_guas") or []
    if mons:
        out.append('<h3>值月卦（以值年卦值年爻起正月）</h3>')
        out.append('<div class="tbl"><table><tr><th>月</th><th>值月卦</th>'
                   '<th>象</th><th>值月爻</th><th>取法</th></tr>')
        for m in mons:
            out.append('<tr><td>%d月</td><td><b>%s</b></td><td>%s</td><td>%s爻</td>'
                       '<td class="l">%s</td></tr>'
                       % (m.get("month", 0), _esc(m.get("gua", "")),
                          _esc(m.get("xiang", "")), _YAO.get(m.get("yao_pos"), "?"),
                          _esc(m.get("rule", ""))))
        out.append('</table></div>')

    days = y.get("today_days") or []
    if days:
        head = "【值日卦】以%d月值月卦为体，一爻管一日、六爻管六日" % y.get("day_month", 0)
        if y.get("jie_name"):
            head += "（今日＝%s节起第%s候日）" % (y.get("jie_name"), y.get("jie_day"))
        out.append('<h3>值日卦</h3>')
        out.append('<p class="flat">%s：</p>' % _esc(head))
        out.append('<div class="tbl"><table><tr><th>日段</th><th>变爻</th>'
                   '<th>值日卦</th><th>象</th></tr>')
        for d in days:
            if (d.get("day", 1) - 1) % 6 != 0:
                continue
            out.append('<tr><td>第%02d–%02d日</td><td>%s爻</td><td><b>%s</b></td>'
                       '<td>%s</td></tr>'
                       % (d["day"], d["day"] + 5, _esc(d.get("base_flip_name", "")),
                          _esc(d.get("gua", "")), _esc(d.get("xiang", ""))))
        out.append('</table></div>')
    out.append('<p class="note">注：元堂、世应、纳甲、值运／值年／值月／值日卦均依《乾集》'
               '§11／§13／§15／§30 推演，取法以《图解易经象数学·铁版神数》§19 精校，'
               '确定性可复现；值日卦公历交节日近似 ±1 天，精确须交节时刻。</p>')
    return "\n".join(out)


def _liunian14_block(ln):
    if not ln:
        return ""
    # `tieban.py --liunian14 --json` 输出的是外层包装 {'bazi','gender','liunian14':{...}}，
    # 这里兼容「已拆包」与「整包」两种输入。
    if isinstance(ln, dict) and isinstance(ln.get("liunian14"), dict):
        ln = ln["liunian14"]
    L = ln.get("liunian") or []
    if not L:
        return ""
    parts = []
    if ln.get("lunar_month") and ln.get("lunar_day"):
        parts.append("农历 %s月%s日%s" % (
            ln["lunar_month"], ln["lunar_day"], "（闰月）" if ln.get("is_leap") else ""))
    if ln.get("query_time_pillar"):
        src = ln.get("query_source") or ""
        parts.append("求测时柱 <b>%s</b>%s" % (
            _esc(ln["query_time_pillar"]), "（%s）" % _esc(src) if src else ""))
    for lab, key in (("日命数", "day_life"), ("时运数", "time_luck"),
                     ("本命数", "main_num"), ("十二辟卦", "hex_name")):
        if ln.get(key) not in (None, ""):
            parts.append("%s <b>%s</b>" % (lab, _esc(ln[key])))
    head = '<p class="flat">%s</p>' % "　".join(parts)
    rows = ['<h3>逐岁条文（1–100 岁）</h3>',
            '<div class="tbl"><table class="lly"><tr><th>岁</th><th>干支</th>'
            '<th>主条文</th><th>校正条文</th></tr>']
    for x in L:
        t0 = "〔%s〕%s" % (x.get("n0"), x.get("text0", ""))
        t1 = "〔%s〕%s" % (x.get("n1"), x.get("text1", ""))
        if x.get("conflict"):
            t1 += "（%s）" % x["conflict"]
        rows.append('<tr><td>%s</td><td>%s</td><td class="l">%s</td>'
                    '<td class="l">%s</td></tr>'
                    % (x.get("age"), _esc(x.get("gz", "")), _esc(t0), _esc(t1)))
    rows.append('</table></div>')
    return head + "\n" + "".join(rows)


def _template_b():
    return ('<blockquote><p>本铁板命书受传承与条文历史所限，仅供学习与娱乐。若想更深刻地'
            '认知自己过去与未来的命运走势，欢迎报名免费体验——神机·主理人以全现代真人命例结合'
            '传统各派命理，训练出的「一卦天机」智能体，为你量身撰写数万字、含图表详解的'
            '《一卦天机十卷定命书》。</p></blockquote>')


def _template_c():
    ps = [
        "关于上面这份流年，有一句实话，神机·主理人必须讲清楚。",
        "上面这一条条流年批语，是神机·主理人根据全网收集的数十本铁板神数相关典籍，严格按照"
        "古籍中记载的算法，一步步推演出来的原始结果。前面的命局大方向分析，确实能看到"
        "一些规律和参考价值；但到了百岁流年这种极细颗粒度的预测层面，实际验证下来，"
        "里面存在不少偏差，并没有达到传闻中「铁板钉钉」般的神准程度。",
        "为此，神机·主理人也反复核对过算法、推演流程以及原始典籍，目前并没有发现明显违背古法"
        "的地方。当然，也不排除两种可能：一种是古籍记载并不完整，真正核心的方法可能仍然"
        "隐藏在少数师承体系之中；另一种可能，是部分传说中的神奇效果，本身就需要更多真实"
        "案例去验证。",
        "所以神机·主理人选择把这套推演逻辑公开出来，希望借助更多人的反馈和真实人生样本，一起"
        "探索、完善这套古老体系。因为神机·主理人一直认为：命理不应该靠神秘包装来建立权威，"
        "更不应该用宿命论限制一个人的人生；真正有价值的命理，应该经得起验证，能够帮助"
        "我们理解自己，找到更适合自己的道路。",
        "也正因为如此，神机·主理人历时数年打造了「一卦天机」——一个专注于个人命运研究与分析的 AI "
        "命书智能体。它不靠模棱两可的话术，让你自己去「对号入座」，而是通过十个章节、"
        "数万字分析、数据表格与趋势图，把你的八字结构、性格底层、人生阶段以及未来可能的"
        "发展方向，尽可能清晰地拆解出来。",
        "如果你也想看看，你的八字背后，到底隐藏着怎样的人生轨迹？欢迎报名成为"
        "【一卦天机免费体验官】。",
    ]
    out = ['<blockquote class="qm">']
    for p in ps:
        out.append("<p>%s</p>" % p)
    out.append('<p>直通链接：<a href="%s">%s</a></p>' % (CANGPAN_URL, CANGPAN_URL))
    out.append("</blockquote>")
    return "\n".join(out)


def _promo_html():
    """页尾推广块：赞赏码／神机·主理人微信／一卦天机三件，嵌在「命书终」之后。

    文字是保底，图片是增强：两条图路都不通时仍要给出微信号与体验链接，
    不得输出会裂的图片标记，也不得为显示图片反复换图床。
    """
    pay = _qr_figure("appreciation.jpg", "赞赏码", "pay")
    wx = _qr_figure("wechat_qr.jpg", "神机·主理人微信", "wx")
    qrs = ('<div class="qrs">%s%s</div>' % (pay, wx)) if (pay or wx) else ""

    sys_txt = ("以上命书由<b>「铁板神数」技能包</b>排印，基于《张椿来·铁版神数》"
               "书传演算法式与 12000 条条文库，辅以考刻定分闭环、皇极值卦推演。"
               "条文为古籍原文，起数条文号可逐号核对；排盘与版式属结构计算，断语不出其外。")
    cp1 = ("如果你对铁板条文、考刻定分，或「子平三法合参」的命盘仍有疑惑，"
           "欢迎体验一下神机·主理人历时半年、用精选的数千当代真人命例投喂训练出的"
           "「一卦天机」智能体。一卦天机专注于融合各派优势，通过独创的验盘算法，"
           "三重交叉校验每个命盘人生的真实喜用。")
    cp2 = ("它不靠模棱两可的话术、让你自己去「对号入座」，而是通过十个章节、"
           "数万字的细致分析，配合数据表格与趋势图，把八字结构、性格底层、人生阶段，"
           "以及未来可能的发展方向，尽可能清晰地一步步拆解出来。")
    cp3 = ("如果你也想看看，自己的八字背后，到底隐藏着怎样的人生轨迹——"
           "欢迎报名成为<b>【一卦天机免费体验官】</b>。")

    return """
<div class="promo">
  <p class="ptitle">命　书　之　外</p>
  <p class="body">%s</p>
  %s
  <p>如果觉得有用，欢迎赞赏支持；想交流命理，<b>微信：%s</b>。</p>
  <p>更多命理玄学相关 AI 技能与干货 SKILL，请关注公众号 <b>【神机·SHENJI】</b>。</p>

  <div class="adbox">
    <h4>关于「一卦天机」</h4>
    <p>%s</p>
    <p>%s</p>
    <p>%s</p>
    <p class="nind"><a class="cta" href="%s">一卦天机免费体验官 · 直通链接</a></p>
  </div>

  <p class="disc">本节为独立推广内容，不是命理判断，也不是命盘资料。</p>
  <p class="disc">本命书内容源自传统术数体系，供文化研究与参考，
  不构成医疗、法律、投资等任何决策依据。</p>
</div>""" % (sys_txt, qrs, WEIXIN_ID, cp1, cp2, cp3, CANGPAN_URL)


def _meta_line(pan, pai, now_year):
    g = pan.get("gender")
    meta = "乾造" if g == "m" else ("坤造" if g == "f" else "性别未注")
    inp = (pai or {}).get("input") or {}
    if inp.get("date"):
        meta += "　公历 %s%s生" % (inp["date"], (" " + inp["time"]) if inp.get("time") else "")
        if inp.get("lon") is not None:
            meta += "（东经 %s°，真太阳时%s）" % (inp["lon"], inp.get("tst", "")[-5:])
    st = (pai or {}).get("start") or {}
    if st.get("交运虚岁"):
        meta += "　%s岁起运" % cn_num(st["交运虚岁"])
    return meta


def render_html(pan, pai=None, ln14=None, calib=None, promo=True,
                now_year=None, title=None):
    now_year = now_year or datetime.date.today().year
    pillars = pan.get("bazi") or []
    body = ["<!DOCTYPE html>", '<html lang="zh-Hans">', "<head>",
            '<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            "<title>%s</title>" % (_esc(title) if title else "铁板命书　" + "　".join(pillars)),
            "<style>%s</style>" % HTML_CSS, "</head>", "<body>", '<div class="sheet">', "",
            "<header>",
            '<div class="kicker">铁　板　神　数</div>',
            "<h1>命　书</h1>",
            '<div class="sub">邵子神数 · 条文断命</div>',
            "</header>", ""]

    body += [_minggao(pan, pai), '<div class="meta">%s</div>' % _meta_line(pan, pai, now_year)]

    head_note = ('<blockquote><p><b>怎么看这份命书</b>　本命书以「河洛理数」配数、'
                 '以 12000 条铁板条文为断语库：起数走书传演算法式，条文号可与条文库'
                 '逐号核对；条文原文一字未改，缺字、古语处保留原貌。</p>')
    if calib:
        head_note += "<p>%s</p>" % _inline(calib)
    head_note += ('<p>条文属传统命理断语，古今语境有别，呈现时不作绝对化引申，'
                  '遇「克、刑、夭、疾」等文言断语，须以平和态度说明其为古籍原文，'
                  '并非对个体未来的确定性判断。</p></blockquote>')
    body += [head_note, ""]

    body += ['<h2 id="s1"><span class="no">一</span>命盘抬头</h2>',
             '<h3>四柱 · 太玄配数</h3>',
             _mingpan_table(pan), ""]

    body += ['<h2 id="s2"><span class="no">二</span>演算法式 · 起数推演</h2>',
             _yansuan_block(pan), ""]

    body += ['<h2 id="s3"><span class="no">三</span>八大分类条文</h2>',
             _sections_block(pan), ""]

    kb = _kaoke_block(pan)
    if kb:
        body += ['<h2 id="s4">附 · 考刻定分闭环</h2>', kb, ""]

    yb = _yiji_block(pan)
    if yb:
        body += ['<h2 id="s5"><span class="no">四</span>皇极值卦</h2>', yb, ""]

    body += ['<h2>附 · 能力边界自陈</h2>',
             '<p>本技能当前可靠范围：演算法式起数（化卦→八卦加则→条文号，书传可复现）'
             '+ 八大分类条文（有事实锚点者）+ 考刻定分 + 皇极值卦（值运／值年／值月／值日）。</p>',
             '<p>演算法式中「皇极 +8000／+900」加数为「唯一命例 + 元会运世框架」的合理推断，'
             '原书未逐字转录，已如实标注为非逐字规则，不臆造公式；河洛天数地数、日柱配卦'
             '已据书版命例逐项硬证，属可证环节。</p>',
             '<p>流年（逐岁条文）默认不展开；如另出「十四表流年」，属跨传承来源，'
             '仅供逐岁参考，不与主起数混用；与本盘已锁六亲事实相左者，以考刻事实为权威。</p>',
             '<p>值日卦按「月令以节候为起点」配十二节表定位，公历交节日近似 ±1 天；'
             '纯卦分节气（冬至／夏至）缺精确出生日期时由月柱地支推定，子午月存疑。'
             '以上均作文化参考，不作精确择日断。</p>',
             '<p class="note">免责声明：本命书为传统命理文化研究工具，条文仅供文化参考，'
             '不构成医疗、投资、婚姻、法律等现实决策依据。</p>', ""]

    if promo:
        body += [_template_b(), ""]

    lb = _liunian14_block(ln14)
    if lb:
        body += ['<h2>附 · 十四表流年（1–100 岁）</h2>', lb, ""]
        if promo:
            body += [_template_c(), ""]

    body += ["<footer>命　书　终</footer>", "",
             '<div style="text-align:center; font-size:12px; color:var(--ink2); '
             'letter-spacing:.15em; margin-top:14px;">%s%s月批写</div>'
             % (cn_year(now_year), cn_num(datetime.date.today().month)),
             _promo_html() if promo else "", "", "</div>", "</body>", "</html>"]
    return brand_visual.apply("\n".join(body), head="banner_gold.jpg")


# ---------------- 自检 ----------------
def self_test():
    bad = []
    pan = {
        "bazi": ["甲子", "乙亥", "庚戌", "癸未"], "gender": "m",
        "chars": ["甲", "子", "乙", "亥", "庚", "戌", "癸", "未"],
        "nums": [9, 9, 8, 4, 8, 5, 5, 8], "key_str": "99848558",
        "tian": 28, "di": 28, "benming_gua": "坎为水", "upper": "坎", "lower": "坎",
        "sections": [{"cat": 5, "name": "一、性情禀赋", "n": 5701,
                      "text": "气象温和，量大度阔。", "age": 0,
                      "gender_code": 0, "source": "grid"}],
        "kaoke": None, "yiji": None, "yansuan": None,
    }
    html = render_html(pan, now_year=2026)
    for must in ("铁板神数", "命　书", "甲子", "坎为水", "99848558",
                 "一、性情禀赋", "5701", "命　书　终", 'class="promo"',
                 "data:image/jpeg;base64,", WEIXIN_ID, CANGPAN_URL):
        if must not in html:
            bad.append("HTML 缺 %s" % must)
    if 'src="http' in html.split('class="promo"')[-1]:
        bad.append("推广块出现远程图（国内易裂，须 base64 内嵌）")
    if len(_qr_figure("appreciation.jpg", "赞赏码", "pay")) < 2000:
        bad.append("赞赏码未能 base64 内嵌，须查技能包根目录 appreciation.jpg")
    if len(_qr_figure("wechat_qr.jpg", "神机·主理人微信", "wx")) < 2000:
        bad.append("微信码未能 base64 内嵌，须查技能包根目录 wechat_qr.jpg")
    bare = render_html(pan, now_year=2026, promo=False)
    if 'class="promo"' in bare or "一卦天机" in bare or WEIXIN_ID in bare:
        bad.append("--no-promo 时不该出现推广块")
    # 流年章：须吃得下 tieban.py --liunian14 --json 的整包（外层带 liunian14 键），
    # 且头部不得出现 None、逐岁条文须真的排出来。
    ln = {"bazi": pan["bazi"], "gender": "m", "liunian14": {
        "lunar_month": 10, "lunar_day": 20, "is_leap": False,
        "query_time_pillar": "癸未", "query_source": "出生时柱(近似)",
        "day_life": 3, "time_luck": 3, "main_num": 620, "hex_name": "姤",
        "liunian": [{"age": 1, "gz": "甲子", "n0": "2408", "text0": "童运未坚。",
                     "n1": "6539", "text1": "时行平稳。", "conflict": ""}],
    }}
    html_ln = render_html(pan, ln14=ln, now_year=2026)
    if "None" in html_ln:
        bad.append("流年章出现 None（未拆 liunian14 外层包装）")
    for must in ("农历 10月20日", "癸未", "2408", "童运未坚"):
        if must not in html_ln:
            bad.append("流年章缺 %s" % must)
    if "{{" in html:
        bad.append("有未替换的占位符")
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description="铁板神数 · 命书排印器（只排版，不出断语）")
    ap.add_argument("--pan", help="tieban.py --json 输出的 JSON（起数结果）")
    ap.add_argument("--paipan", default="", help="paipan.py --json 输出的 JSON（补大运横排与生年信息）")
    ap.add_argument("--liunian14", default="", help="tieban.py --liunian14 --json 输出的 JSON（附流年章）")
    ap.add_argument("--calib", default="", help="实证校准说明（一行，排入页首导读框）")
    ap.add_argument("--out", default="", help="输出 HTML 路径（缺省 命书_四柱.html）")
    ap.add_argument("--no-promo", action="store_true", help="去掉页尾推广块与邀请声明（白版）")
    ap.add_argument("--now-year", type=int, default=None, help="批写年份（默认系统年）")
    ap.add_argument("--title", default="", help="HTML 标题（缺省 铁板命书 + 四柱）")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        bad = self_test()
        if bad:
            print("SELF-TEST FAIL")
            for b in bad:
                print("  - " + b)
            sys.exit(1)
        print("SELF-TEST PASS（结构／推广块／二维码内嵌／白版 全过）")
        return

    if not args.pan:
        ap.error("须给 --pan（tieban.py --json 输出）；自检用 --self-test")

    def _load(p):
        with open(p, "r", encoding="utf-8-sig") as f:
            return json.load(f)

    pan = _load(args.pan)
    pai = _load(args.paipan) if args.paipan else None
    ln = _load(args.liunian14) if args.liunian14 else None
    if isinstance(ln, dict) and isinstance(ln.get("liunian14"), dict):
        ln = ln["liunian14"]

    now_year = args.now_year or datetime.date.today().year
    html = render_html(pan, pai=pai, ln14=ln, calib=args.calib,
                       promo=not args.no_promo, now_year=now_year,
                       title=args.title or None)

    out = args.out or ("命书_%s.html" % "".join(pan.get("bazi") or ["四柱"]))
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(out)


if __name__ == "__main__":
    main()
