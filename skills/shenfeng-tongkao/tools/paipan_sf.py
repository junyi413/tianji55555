"""神峰通考 · 结构层（sf-structure）

在 paipan.py（排盘内核）之上，按《神峰通考》口径再补三项结构，输出命书渲染所需的 json：

  一、取格候选（序 1–6）：月令本气／同类异干／中气的透与不透，逐序给出候选格名与依据。
      只给候选，不代裁；有两条可立者并列，取舍归断法层。
  二、空亡双起：年柱旬、日柱旬各自起空，落点分记，不混断。
  三、藏透表：四支所藏逐字标"藏于本气／中气／余气"与"透于何干、不透"。
      断法层据此定"药在何字、在干用事或在支藏伏"，本器只摆事实。

用法：
  python paipan_sf.py --pillars 甲子 乙亥 庚戌 癸未 --gender 男 --birth-year 1984 --out pan.json
  python paipan_sf.py --date 1984-11-20 --time 10:30 --lon 116.4 --gender 男 --out pan.json

本文件不含任何断语，也不得把 --ge 的输出直接当结论。
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paipan as core  # noqa: E402

POS = core.POS
CANG = core.CANG
STEMS = core.STEMS
BRANCHES = core.BRANCHES
WX_OF = core.WX_OF

GE_NAME = {
    "比肩": "比肩", "劫财": "劫财",
    "食神": "食神格", "伤官": "伤官格",
    "偏财": "偏财格", "正财": "正财格",
    "七杀": "七杀格", "正官": "正官格",
    "偏印": "偏印格", "正印": "正印格",
}
CAIGUAN = ("正财", "偏财", "正官", "七杀")


def _ss(day, x):
    return core.shishen(day, x)


def _cang_pos(branch, gan):
    """藏干在某支中的位次：本气／中气／余气。"""
    seq = CANG[branch]
    k = seq.index(gan)
    return ("本气", "中气", "余气")[k] if k < 3 else "余气"


def ge_candidates(pillars):
    """按月令取格优先级序 1–6，给候选格名与依据。返回列表（可能不止一条）。"""
    day = pillars[2][0]
    mz = pillars[1][1]
    stems = [p[0] for p in pillars]
    cang = CANG[mz]
    ben = cang[0]
    zhong = cang[1] if len(cang) > 1 else None
    ss_ben = _ss(day, ben)
    out = []

    tou_ben = ben in stems
    # 同类异干：与月令本气同五行、不同天干（同五行内不存在同阴阳之异干），且透出
    tong = [g for g in STEMS if g != ben and WX_OF[g] == WX_OF[ben] and g in stems]
    tou_zhong = bool(zhong) and zhong in stems
    ss_zhong = _ss(day, zhong) if zhong else None

    if tou_ben:
        out.append({"序": 1, "格": GE_NAME.get(ss_ben, ss_ben),
                    "注": "本气透干",
                    "依据": "月支%s本气%s（%s）透于%s" % (
                        mz, ben, ss_ben, "、".join(
                            POS[i] + "干" for i, g in enumerate(stems) if g == ben)),
                    "置信": "高"})
    elif tong:
        out.append({"序": 2, "格": GE_NAME.get(ss_ben, ss_ben),
                    "注": "本气未透·同类透干",
                    "依据": "月支%s本气%s（%s）不透；%s同属%s而异性，透于%s——按序 2 仍以本气立格，"
                            "透出者并入同气并用" % (
                                mz, ben, ss_ben,
                                "、".join(tong), WX_OF[ben],
                                "、".join(POS[i] + "干" for i, g in enumerate(stems) if g in tong)),
                    "置信": "中高",
                    "并列路径": "若以「支中所藏为限」解序 2，则退序 3 取中气%s之%s" % (
                        zhong or "—", GE_NAME.get(ss_zhong, ss_zhong or "—"))})

    if not (tou_ben or tong) and tou_zhong and ss_zhong in (
            "正财", "偏财", "正官", "七杀", "正印", "偏印", "食神", "伤官"):
        out.append({"序": 3, "格": GE_NAME.get(ss_zhong, ss_zhong),
                    "注": "月令本气未用事·中气透出",
                    "依据": "月支%s本气%s不透，中气%s（%s）透出" % (mz, ben, zhong, ss_zhong),
                    "置信": "中"})

    if not out:
        for i in (0, 3):
            for g in [stems[i]]:
                if _ss(day, g) in CAIGUAN:
                    out.append({"序": 4, "格": GE_NAME.get(_ss(day, g)),
                                "注": "格不由月令",
                                "依据": "月令本中气俱不透，%s干透%s（%s），依「有杀只论杀，无杀方论用」取格"
                                        % (POS[i], g, _ss(day, g)),
                                "置信": "中"})

    if not out:
        if ss_ben in ("比肩", "劫财"):
            lu, ren = core.LU.get(day), core.REN.get(day)
            if mz == ren:
                nm, why = "阳刃格", "月支%s即日主之刃" % mz
            elif mz == lu:
                nm, why = "建禄格", "月支%s即日主之禄" % mz
            else:
                nm, why = "比劫格（月令为比劫）", "月支%s为本气%s，非禄非刃" % (mz, ss_ben)
            out.append({"序": 5, "格": nm, "注": "月令为比劫·不透他神",
                        "依据": why + "；不得入外格", "置信": "中高"})

    if not out:
        out.append({"序": 6, "格": "外格（待定）", "注": "正格不立",
                    "依据": "月令本中气俱不透、年月时干无财官可取，方入外格", "置信": "低"})
    return out


def _xunkong(pillar):
    """某柱所属旬名与所空二支。"""
    idx = core.JIAZI.index(pillar)
    head = idx // 10 * 10
    return core.JIAZI[head][:2], [BRANCHES[(head + 10) % 12], BRANCHES[(head + 11) % 12]]


def kong_qi(r):
    """空亡双起：年柱旬、日柱旬各起一组，落点分记。即便原局无该支，也须列出（属待应）。"""
    groups = []
    for src, label, pillar in (("年", "空亡（年起）", r["pillars"][0]),
                               ("日", "空亡（日起）", r["pillars"][2])):
        hits = [h for h in r.get("kong_hits", []) if h.get("旬位") == src]
        if hits:
            xun, kong = hits[0]["旬"], hits[0]["空"]
        else:
            xun, kong = _xunkong(pillar)
        groups.append({
            "起": src,
            "标题": label,
            "柱": pillar,
            "旬": xun,
            "空": kong,
            "落": [{"支": h["落"], "位": h["位"]} for h in hits],
            "待应": not hits,
        })
    return groups


def cangtou(pillars):
    """藏透表：逐支逐字标藏位与透干情况。"""
    stems = [p[0] for p in pillars]
    rows = []
    for i, p in enumerate(pillars):
        for g in CANG[p[1]]:
            rows.append({
                "柱": POS[i], "支": p[1], "干": g,
                "五行": WX_OF[g], "十神": _ss(pillars[2][0], g),
                "藏位": _cang_pos(p[1], g),
                "透": [POS[j] + "干" for j, s in enumerate(stems) if s == g],
            })
    for r in rows:
        r["状态"] = ("透于" + "、".join(r["透"])) if r["透"] else "藏而不透"
    return rows


def build(args):
    if args.pillars:
        r = core.paipan_from_pillars(args.pillars, args.gender, args.birth_year,
                                     args.start_age, args.name)
    else:
        from datetime import date
        d = date.fromisoformat(args.date)
        hh, mm = (int(x) for x in args.time.split(":"))
        r = core.paipan(d, "%02d:%02d" % (hh, mm), args.gender, args.lon, args.name)
        if args.start_age is not None:
            r["start"] = dict(r.get("start") or {})
            r["start"]["交运虚岁"] = args.start_age
            r["start"]["虚岁"] = args.start_age
            r["dayun_rows"] = core.dayun_rows(r["dayun"], d.year, args.start_age)
            r["current"] = next((x for x in r["dayun_rows"] if x["now"]), None)
    core._attach_shensha(r, bool(args.shensha))
    core._attach_liuyue(r, args.liuyue)

    if not r.get("error"):
        r["ge"] = ge_candidates(r["pillars"])
        r["kong_qi"] = kong_qi(r)
        r["cangtou"] = cangtou(r["pillars"])
        # 月令与本气标记，供命书排版用
        r["yueling"] = {
            "支": r["pillars"][1][1],
            "本气": CANG[r["pillars"][1][1]][0],
            "本气十神": _ss(r["pillars"][2][0], CANG[r["pillars"][1][1]][0]),
            "中气": (CANG[r["pillars"][1][1]][1] if len(CANG[r["pillars"][1][1]]) > 1 else None),
        }
    r["sf_scope"] = "结构层只算事实，不出断语；取格候选须由断法层裁一条并给理由"
    return r


def main():
    ap = argparse.ArgumentParser(description="神峰通考·结构层（只算结构，不出断语）")
    ap.add_argument("--pillars", nargs=4, help="四柱：年 月 日 时（例：甲子 乙亥 庚戌 癸未）")
    ap.add_argument("--date", help="公历生日 YYYY-MM-DD")
    ap.add_argument("--time", help="出生时刻 HH:MM（北京时间）")
    ap.add_argument("--lon", type=float, help="出生地经度（东经为正），不给则不做真太阳时校正")
    ap.add_argument("--gender", required=True, choices=["男", "女"])
    ap.add_argument("--birth-year", type=int, help="出生公元年")
    ap.add_argument("--start-age", type=int, help="交运虚岁（不是折年数）")
    ap.add_argument("--name", default="")
    ap.add_argument("--shensha", action="store_true", help="并出神煞（本书只作辅断，默认不出）")
    ap.add_argument("--liuyue", nargs="?", const="now", metavar="年", help="并出流月干支")
    ap.add_argument("--out", help="输出 json 路径；不给则打印到屏幕")
    a = ap.parse_args()
    if not a.pillars and not (a.date and a.time):
        ap.error("须给 --pillars 四柱，或 --date 与 --time")
    r = build(a)
    txt = json.dumps(r, ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(txt)
        print("已写出：%s" % a.out)
    else:
        sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None
        print(txt)
    sys.exit(0 if r.get("all_pass") else 1)


if __name__ == "__main__":
    main()
