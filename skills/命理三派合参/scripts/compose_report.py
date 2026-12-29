#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
命理三派合参 · 报告排印层
==========================================
读 collect.py 汇总的 JSON + agent 写的断语 JSON，排成单文件离线 HTML。
卷末固定内嵌：不免费算命声明 + 赞赏码/微信码 + 一卦天机推广（神机·主理人配置）。
"""
import brand_visual
import argparse, base64, html, json, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_IMG = f"{BASE}/assets/appreciation.jpg"
QR_IMG  = f"{BASE}/assets/wechat_qr.jpg"

def b64(p):
    with open(p, "rb") as f:
        return base64.b64encode(f.read()).decode()

def e(s):
    """HTML 转义，断语中含 < > & 时安全。"""
    return html.escape(str(s if s is not None else ""))

def tr(cells, cls=None):
    attrs = f' class="{cls}"' if cls else ""
    return "<tr" + attrs + ">" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"

def build_meta(m):
    pil = " · ".join(m.get("pillars") or [])
    bits = [f"<b>四柱</b>　{e(pil)}"]
    if m.get("gender"):    bits.append(f"<b>性别</b>　{e(m['gender'])}命")
    if m.get("birth_year"):bits.append(f"<b>生年</b>　{e(m['birth_year'])}")
    if m.get("lon"):       bits.append(f"<b>出生地经度</b>　东经 {e(m['lon'])}°")
    return "<br>".join(bits)

def build_dayun(sf):
    rows = (sf or {}).get("dayun_rows") or []
    head = "<tr><th>大运</th><th>虚岁</th><th>公历</th></tr>"
    body = ""
    for r in rows:
        cls = "now" if r.get("now") else None
        body += tr([e(r.get("gz")), f"{e(r.get('xu1'))}–{e(r.get('xu2'))}",
                    f"{e(r.get('y1'))}–{e(r.get('y2'))}"], cls)
    return head + body

def build_tiaowen(tb):
    secs = (tb or {}).get("sections") or []
    head = "<tr><th>算法分类</th><th>条文号</th><th>库中原文</th></tr>"
    body = ""
    for s in secs:
        body += ("<tr><td>" + e(s.get("name")) + "</td><td>〔" + e(s.get("n")) + "〕</td>"
                 + '<td class="l">' + e(s.get("text")) + "</td></tr>")
    return head + body

TPL = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root{ --ink:#1c1a17; --sub:#6b6459; --red:#9e2b25; --line:#d9d1c4; --paper:#fbf8f2; --gold:#a8894c; }
  *{ box-sizing:border-box; }
  body{ margin:0; background:#efe9dd; color:var(--ink); font-family:"Songti SC","SimSun","Noto Serif CJK SC",serif; line-height:1.9; }
  .page{ max-width:860px; margin:32px auto; background:var(--paper); padding:56px 64px 48px; box-shadow:0 8px 40px rgba(0,0,0,.12); border:1px solid var(--line); }
  h1{ font-size:30px; text-align:center; margin:0 0 6px; letter-spacing:4px; }
  .subtitle{ text-align:center; color:var(--sub); letter-spacing:2px; margin-bottom:8px; font-size:14px; }
  .rule{ height:3px; background:linear-gradient(90deg,transparent,var(--red),transparent); margin:22px 0 30px; }
  h2{ font-size:20px; margin:36px 0 12px; padding-left:12px; border-left:5px solid var(--red); letter-spacing:2px; }
  h3{ font-size:16px; margin:22px 0 8px; color:var(--red); letter-spacing:1px; }
  p{ margin:8px 0; text-align:justify; }
  .meta{ background:#f4eee2; border:1px solid var(--line); padding:16px 20px; border-radius:4px; font-size:15px; }
  .meta b{ color:var(--red); }
  table{ width:100%; border-collapse:collapse; margin:14px 0; font-size:14px; }
  th,td{ border:1px solid var(--line); padding:9px 10px; text-align:center; }
  th{ background:#f0e8d9; font-weight:normal; color:var(--sub); }
  td.l{ text-align:left; }
  tr.now td{ background:#f7e9e4; font-weight:bold; color:var(--red); }
  .quote{ background:#f7f2e8; border-left:4px solid var(--gold); padding:10px 16px; margin:12px 0; color:#4a443c; }
  .verdict{ background:#fbf4e6; border:2px solid var(--gold); padding:18px 22px; margin:16px 0; border-radius:4px; }
  .verdict .big{ font-size:26px; color:var(--red); font-weight:bold; letter-spacing:2px; }
  .grid{ display:flex; gap:18px; flex-wrap:wrap; margin:16px 0; }
  .card{ flex:1; min-width:200px; background:#fff; border:1px solid var(--line); border-radius:6px; padding:16px 18px; }
  .card h4{ margin:0 0 8px; color:var(--red); font-size:16px; letter-spacing:1px; }
  .card .lv{ font-size:22px; font-weight:bold; margin:6px 0; }
  .promo{ margin-top:44px; border-top:3px double var(--line); padding-top:26px; }
  .notice{ background:#fff6ee; border:1px dashed var(--gold); padding:14px 18px; margin:18px 0; font-size:15px; }
  .qr{ display:flex; gap:40px; justify-content:center; align-items:flex-start; margin:22px 0; flex-wrap:wrap; }
  .qr figure{ margin:0; text-align:center; }
  .qr img{ width:172px; height:172px; border:6px solid #fff; box-shadow:0 2px 12px rgba(0,0,0,.14); border-radius:4px; }
  .qr figcaption{ margin-top:8px; color:var(--sub); font-size:13px; }
  .cta{ display:inline-block; background:var(--red); color:#fff; padding:11px 30px; border-radius:6px; text-decoration:none; font-size:16px; letter-spacing:1px; }
  .foot{ text-align:center; color:var(--sub); font-size:12px; margin-top:26px; line-height:1.8; }
  @media print{ body{background:#fff;} .page{box-shadow:none;margin:0;border:none;} }
</style>
</head>
<body>
<div class="page">

  <h1>__TITLE__</h1>
  <div class="subtitle">神峰通考 × 谁是A9大佬 × 铁板神数　｜　__WHO__</div>
  <div class="rule"></div>

  <div class="meta">__META__</div>

  <h2>一、排盘基准（三派共用）</h2>
  <p>三套技能各自起数，底层四柱、起运与大运一致——这是三派合参的共同地基。</p>
  <table>__DAYUN__</table>
  <p style="text-align:left;color:var(--sub);font-size:13px;">五行分布：__WUXING__</p>

  <h2>二、神峰通考 · 格局病药</h2>
  <table>__SF_KV__</table>
  <div class="quote">__SF_TEXT__</div>

  <h2>三、谁是A9大佬 · 财富层级</h2>
  <div class="verdict">
    <div>财富等级判定</div>
    <div class="big">__A9_LEVEL__</div>
    <div style="font-size:14px;color:var(--sub);">口径：A9＝亿级 / A8＝千万级 / 打工层＝仅有薪水</div>
  </div>
  <p>__A9_TEXT__</p>

  <h2>四、铁板神数 · 条文考刻</h2>
  <p>书传演算法式起数，条文号可对 12000 条文库逐号核对。太玄配数：__CHARS__；天数 __TIAN__／地数 __DI__；本命卦 <b>__BENMING__</b>。</p>
  <table>__TIAOWEN__</table>
  <p>__TB_TEXT__</p>

  <h2>五、三派合参 · 综论</h2>
  <div class="grid">
    <div class="card"><h4>神峰通考</h4><div>格局 · 病药</div><div class="lv">__SF_LEVEL__</div></div>
    <div class="card"><h4>谁是A9大佬</h4><div>财富层级</div><div class="lv" style="color:var(--red);">__A9_LEVEL__</div></div>
    <div class="card"><h4>铁板神数</h4><div>条文考刻</div><div class="lv">__TB_KE__</div></div>
  </div>
  <p><b>三派共识</b>：__CONSENSUS__</p>
  <p><b>三派分歧（如实并列）</b>：__DIVERGENCE__</p>
  <p style="color:var(--sub);font-size:13px;"><b>能力边界</b>：__BOUNDARY__</p>

  <div class="promo">
    <div class="notice">
      <b>丑话说在前头——这不是免费算命。</b> 三派起数排盘、条文逐条核对、格局病药推演，皆费心费时；本册系神机·主理人费心排印之作，随喜结缘，各凭心意，但求问命者慎之、信者自明。
    </div>
    <p>若这几页替你把心里一个结解开了，想看更深的——性格底层、婚姻与健康应期、六亲与逐年走势，可扫码添加微信，或看下方十卷命书。</p>
    <div class="qr">
      <figure><img src="data:image/jpeg;base64,__APP__" alt="赞赏码"><figcaption>赞赏码 · 随喜结缘</figcaption></figure>
      <figure><img src="data:image/jpeg;base64,__QR__" alt="微信二维码"><figcaption>微信 · 神机·主理人　SVIP13419</figcaption></figure>
    </div>
    <p style="text-align:center;">「一卦天机」以十卷拆一造，自命局、格局、病药推到六亲、性情、疾厄与逐年应期；眼下招一百名体验官，满即止。</p>
    <p style="text-align:center;"><a class="cta" href="https://tianji55555.cc.cd">一卦天机 · 招募一百名体验官</a></p>
    <p class="foot">
      微信内长按识别，或点开上方链接。命书只报结构，不断死生；运在人走，不在纸上。<br>
      公众号【神机·SHENJI】出品　｜　微信：SVIP13419　｜　本分析仅供文化研究与娱乐参考，不构成任何现实决策依据。
    </p>
  </div>

</div>
</body>
</html>
'''

def render(d, v, name, title, out):
    m, sf, tb = d.get("meta", {}), d.get("shenfeng") or {}, d.get("tieban") or {}
    who = name or m.get("name") or "命造"

    vsf = v.get("shenfeng") or {}
    va9 = v.get("a9") or {}
    vtb = v.get("tieban") or {}
    vsyn = v.get("synthesis") or {}

    sf_pairs = []
    if vsf.get("ge"):   sf_pairs.append(("取格", vsf["ge"]))
    if vsf.get("bing"): sf_pairs.append(("病", vsf["bing"]))
    if vsf.get("yao"):  sf_pairs.append(("药", vsf["yao"]))
    sf_kv = "<tr><th>项</th><th>判定</th></tr>" + "".join(
        f"<tr><td>{e(k)}</td><td class='l'>{e(val)}</td></tr>" for k, val in sf_pairs)

    wuxing = " · ".join(f"{k} {val}" for k, val in (sf or {}).get("wuxing", {}).items())
    chars = " ".join(tb.get("chars") or [])

    reps = {
        "__TITLE__": e(title),
        "__WHO__": e(who),
        "__META__": build_meta(m),
        "__DAYUN__": build_dayun(sf),
        "__WUXING__": e(wuxing),
        "__SF_KV__": sf_kv,
        "__SF_TEXT__": e(vsf.get("text", "")),
        "__A9_LEVEL__": e(va9.get("level") or "—"),
        "__A9_TEXT__": e(va9.get("text", "")),
        "__CHARS__": e(chars),
        "__TIAN__": e(tb.get("tian")),
        "__DI__": e(tb.get("di")),
        "__BENMING__": e(tb.get("benming_gua") or "—"),
        "__TIAOWEN__": build_tiaowen(tb),
        "__TB_TEXT__": e(vtb.get("text", "")),
        "__SF_LEVEL__": e(vsf.get("level") or "—"),
        "__TB_KE__": e(vtb.get("ke") or "—"),
        "__CONSENSUS__": e(vsyn.get("consensus", "")),
        "__DIVERGENCE__": e(vsyn.get("divergence", "")),
        "__BOUNDARY__": e(vsyn.get("boundary", "")),
        "__APP__": b64(APP_IMG),
        "__QR__": b64(QR_IMG),
    }
    page = TPL
    for k, val in reps.items():
        page = page.replace(k, val)

    leftovers = [w for w in ["盘叔", "cpms1988", "苍盘", "野生你盘叔",
                              "rLHeB6iBJYMZy78PkxHpnQ", "9NFaItizyhEpjDzmTyEcPQ"]
                 if w in page]
    if leftovers:
        print("[warn] 检测到旧推广信息残留:", leftovers, file=sys.stderr)

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(brand_visual.apply(page, head="banner_bagua.jpg"))
    print(f"[OK] 报告写入 {out}  ({os.path.getsize(out)} B)")
    print("     内嵌图: 赞赏码 + 微信码 | 不免费算命声明: ✓ | 新推广配置: ✓")

def main():
    ap = argparse.ArgumentParser(description="三派合参·报告排印")
    ap.add_argument("--data", required=True, help="collect.py 汇总 JSON")
    ap.add_argument("--verdict", required=True, help="agent 断语 JSON")
    ap.add_argument("--name", default="", help="命主称呼")
    ap.add_argument("--title", default="三派合参 · 综合命理分析报告")
    ap.add_argument("--out", required=True, help="输出 HTML 路径")
    a = ap.parse_args()
    d = json.load(open(a.data, encoding="utf-8"))
    v = json.load(open(a.verdict, encoding="utf-8"))
    render(d, v, a.name, a.title, a.out)

if __name__ == "__main__":
    main()
