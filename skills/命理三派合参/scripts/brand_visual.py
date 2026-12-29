# -*- coding: utf-8 -*-
"""神机 SHENJI 品牌视觉注入：本地图片 base64 内嵌，保证命书单文件自包含。"""
import base64
import pathlib
import re

BRAND_DIR = pathlib.Path(__file__).resolve().parents[1] / "assets" / "brand"

CSS = """
.sheet.with-brand, .page.with-brand{padding-top:0 !important;}
.brand-head{overflow:hidden;border-bottom:1px solid var(--line);background:var(--paper);}
.brand-head img{display:block;width:100%;height:auto;}
.promo-banner{margin:0 0 16px;border-bottom:1px solid var(--line);}
.promo-banner img{display:block;width:100%;height:auto;}
.brand-strip{display:flex;align-items:center;gap:14px;margin:18px 0;padding:12px 0;
  border-top:1px solid var(--line);border-bottom:1px solid var(--line);}
.brand-strip img{border-radius:2px;}
.brand-sq{width:55%;height:auto;}
.brand-pt{width:auto;height:148px;margin-left:auto;}
@media(max-width:640px){.brand-strip{flex-wrap:wrap;}.brand-sq{width:100%;}.brand-pt{height:120px;margin:0 auto;}}
"""


def _img(name, cls, alt):
    p = BRAND_DIR / name
    if not p.is_file():
        return ""
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return '<img class="%s" src="data:image/jpeg;base64,%s" alt="%s">' % (cls, b64, alt)


def apply(html, head="banner_gold.jpg"):
    """把品牌图融进命书页眉与推广块；无素材时静默回退，不改变原有结构。"""
    if not BRAND_DIR.is_dir() or "class=\"brand-head\"" in html:
        return html
    # 从 .sheet / .page 样式取水平内边距，使页眉 banner 与纸面齐边
    xpad = None
    m = re.search(r"\.(?:sheet|page)\s*\{[^}]*padding\s*:\s*\d+(?:px)?\s+(\d+)px", html)
    if m:
        xpad = int(m.group(1))
    css = CSS
    if xpad:
        css += "\n.brand-head{margin:0 -%dpx 24px;}\n" % xpad
    if "</style>" in html:
        html = html.replace("</style>", css + "</style>", 1)

    head_html = '<div class="brand-head">%s</div>' % _img(head, "brand-head-img", "神机 SHENJI")
    for anchor in ('<div class="sheet">', '<div class="page">', "<body>"):
        if anchor in html:
            new = anchor.replace("<div ", '<div class="with-brand" ', 1) if anchor.startswith("<div") else anchor
            html = html.replace(anchor, new + "\n" + head_html, 1)
            break

    if 'class="promo"' in html:
        pb = '<div class="promo-banner">%s</div>' % _img("banner_black.jpg", "promo-banner-img", "神机 SHENJI")
        html = html.replace('class="promo">', 'class="promo">\n  ' + pb, 1)
        tail = ('<div class="brand-strip">'
                + _img("square_gold.jpg", "brand-sq", "神机 · 观象")
                + _img("portrait_gold.jpg", "brand-pt", "神机 SHENJI")
                + '</div>')
        promo_part = html.split('class="promo"', 1)[1]
        if '<p class="disc">' in promo_part:
            pos = html.rfind('<p class="disc">')
            html = html[:pos] + tail + "\n  " + html[pos:]
        else:
            # 推广块无 disc 锚点时，放在二维码之后
            qpos = html.find('</div>', html.find('class="promo"'))
            if qpos > 0:
                html = html[:qpos] + tail + "\n" + html[qpos:]
    return html
