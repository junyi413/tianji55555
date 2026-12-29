#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
命理三派合参 · 数据收集层
==========================================
只调用三个已安装命理技能的【确定性脚本】，把产出汇总成一份 JSON。
不做任何命理判断、不写断语——判断性内容由 agent 按三派 SKILL.md 另写。

依赖技能脚本（自包含包内置于 <包根>/skills/，回退到全局技能目录）：
  - shenfeng-tongkao/tools/paipan_sf.py   （神峰结构层排盘）
  - tieban-shenshu/scripts/tieban.py       （铁板起数+皇极+考刻+流年）

两种入口：
  1) 四柱入口：--pillars 乙丑 戊子 癸巳 丁巳
  2) 生日入口：--date 1985-12-20 --time 09:35 --lon 113.4（脚本自算真太阳时/起运）
"""
import argparse, json, os, subprocess, sys

# 包根 = scripts/ 的上一级；自包含包在 <包根>/skills/ 内置原子技能
PKG_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLOBAL_SKILLS = "/root/.codebuddy/skills"

def resolve_dep(rel):
    """rel 形如 shenfeng-tongkao/tools/paipan_sf.py；优先包内，回退全局。"""
    for base in (os.path.join(PKG_ROOT, "skills"), GLOBAL_SKILLS):
        p = os.path.join(base, rel)
        if os.path.isfile(p):
            return p
    return os.path.join(GLOBAL_SKILLS, rel)  # 仍返回默认路径，交由 run_json 报错

SF_PAIPAN = resolve_dep("shenfeng-tongkao/tools/paipan_sf.py")
TB_MAIN   = resolve_dep("tieban-shenshu/scripts/tieban.py")
PY = sys.executable


def run_json(cmd, label):
    """跑子脚本并把 stdout 当 JSON 解析；失败返回 None 并打印原因（不中断其余）。"""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    except Exception as e:
        print(f"[warn] {label} 执行异常: {e}", file=sys.stderr)
        return None
    if r.returncode != 0:
        print(f"[warn] {label} 退出码 {r.returncode}: {r.stderr.strip()[:300]}", file=sys.stderr)
        return None
    try:
        return json.loads(r.stdout)
    except Exception as e:
        print(f"[warn] {label} 输出非 JSON: {e} | 前200字: {r.stdout[:200]}", file=sys.stderr)
        return None


def main():
    ap = argparse.ArgumentParser(description="三派合参·数据收集（确定性脚本汇总，不出断语）")
    # 入口二选一
    ap.add_argument("--pillars", nargs=4, metavar=("年", "月", "日", "时"), help="四柱，如 乙丑 戊子 癸巳 丁巳")
    ap.add_argument("--date", help="公历生日 YYYY-MM-DD（生日入口）")
    ap.add_argument("--time", default="09:00", help="出生时刻 HH:MM（北京时间，配合 --date）")
    ap.add_argument("--lon", type=float, help="出生地东经（如 113.4），给则做真太阳时校正")
    ap.add_argument("--gender", required=True, choices=["男", "女"], help="性别")
    ap.add_argument("--birth-year", type=int, help="出生公历年（四柱入口断层用）")
    ap.add_argument("--qiyun", type=int, help="起运虚岁（不给则由生日入口脚本自算）")
    ap.add_argument("--name", default="", help="命主称呼")
    ap.add_argument("--now-year", type=int, help="问事时点年（可复现）")
    ap.add_argument("--now-month", type=int, help="问事时点月")
    ap.add_argument("--now-day", type=int, help="问事时点日")
    # 铁板考刻
    ap.add_argument("--kaoke-facts", help="铁板考刻事实 JSON 字符串")
    # 十四表流年
    ap.add_argument("--with-liunian14", action="store_true", help="是否出十四表流年")
    ap.add_argument("--lunar-month", type=int, help="农历出生月（配合流年）")
    ap.add_argument("--lunar-day", type=int, help="农历出生日（配合流年）")
    ap.add_argument("--lunar-leap", action="store_true", help="农历出生月为闰月")
    ap.add_argument("--query-hour", help="求测时柱（缺省回退出生时柱）")
    ap.add_argument("--out", required=True, help="汇总 JSON 输出路径")

    a = ap.parse_args()
    if not a.pillars and not a.date:
        ap.error("需给 --pillars 或 --date 之一")
    if a.with_liunian14 and (not a.lunar_month or not a.lunar_day):
        ap.error("--with-liunian14 需配合 --lunar-month 与 --lunar-day")

    pillars = list(a.pillars) if a.pillars else None

    # ---------- 1) 神峰排盘 ----------
    sf_cmd = [PY, SF_PAIPAN, "--gender", a.gender]
    if a.date:
        sf_cmd += ["--date", a.date, "--time", a.time]
        if a.lon is not None:
            sf_cmd += ["--lon", str(a.lon)]
    else:
        sf_cmd += ["--pillars"] + pillars
    if a.birth_year:
        sf_cmd += ["--birth-year", str(a.birth_year)]
    # 四柱入口需要 start-age；生日入口脚本自算，不传
    if a.pillars and a.qiyun:
        sf_cmd += ["--start-age", str(a.qiyun)]
    sf = run_json(sf_cmd, "神峰排盘")

    # 四柱以神峰产出为准（生日入口由脚本真太阳时校正后定）
    if sf and sf.get("pillars"):
        pillars = sf["pillars"]
    if not pillars:
        ap.error("未能确定四柱，无法继续起数")

    # ---------- 2) 铁板起数（含皇极/考刻）----------
    tb_cmd = [PY, TB_MAIN, "--year", pillars[0], "--month", pillars[1],
              "--day", pillars[2], "--hour", pillars[3], "--gender", a.gender]
    if a.birth_year:
        tb_cmd += ["--birth-year", str(a.birth_year)]
    if a.qiyun:
        tb_cmd += ["--qiyun", str(a.qiyun)]
    tb_now = {}
    if a.now_year:  tb_now["--now-year"] = str(a.now_year)
    if a.now_month: tb_now["--now-month"] = str(a.now_month)
    if a.now_day:   tb_now["--now-day"] = str(a.now_day)
    for k, v in tb_now.items():
        tb_cmd += [k, v]
    if a.kaoke_facts:
        tb_cmd += ["--kaoke", "--kaoke-facts", a.kaoke_facts]
    tb_cmd += ["--json"]
    tb = run_json(tb_cmd, "铁板起数")

    # ---------- 3) 十四表流年（可选）----------
    ll = None
    if a.with_liunian14:
        ll_cmd = [PY, TB_MAIN, "--year", pillars[0], "--month", pillars[1],
                  "--day", pillars[2], "--hour", pillars[3], "--gender", a.gender,
                  "--liunian14", "--lunar-month", str(a.lunar_month),
                  "--lunar-day", str(a.lunar_day)]
        if a.lunar_leap:    ll_cmd += ["--lunar-leap"]
        if a.query_hour:    ll_cmd += ["--query-hour", a.query_hour]
        if a.birth_year:    ll_cmd += ["--birth-year", str(a.birth_year)]
        if a.qiyun:         ll_cmd += ["--qiyun", str(a.qiyun)]
        for k, v in tb_now.items():
            ll_cmd += [k, v]
        ll_cmd += ["--json"]
        ll = run_json(ll_cmd, "十四表流年")

    # ---------- 汇总 ----------
    def slim_sf(d):
        if not d: return None
        keep = {}
        for k in ["pillars", "detail", "wuxing", "start", "current", "dayun_rows",
                  "ge", "yueling", "relations", "kong_judge", "missing", "lushen",
                  "checks", "all_pass", "sf_scope"]:
            if k in d: keep[k] = d[k]
        return keep

    def slim_tb(d):
        if not d: return None
        keep = {}
        for k in ["bazi", "chars", "nums", "tian", "di", "benming_xiang", "benming_gua",
                  "upper", "lower", "sections", "kaoke", "yiji", "yansuan"]:
            if k in d: keep[k] = d[k]
        return keep

    out = {
        "meta": {
            "name": a.name, "gender": a.gender, "pillars": pillars,
            "birth_year": a.birth_year, "lon": a.lon,
            "now_year": a.now_year, "now_month": a.now_month, "now_day": a.now_day,
            "has_shenfeng": sf is not None, "has_tieban": tb is not None,
            "has_liunian14": ll is not None,
        },
        "shenfeng": slim_sf(sf),
        "tieban": slim_tb(tb),
        "liunian14": (ll.get("liunian14") if ll else None),
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"[OK] 汇总写入 {a.out}  ({os.path.getsize(a.out)} B)")
    print(f"     神峰={'✓' if sf else '✗'}  铁板={'✓' if tb else '✗'}  流年={'✓' if ll else '✗'}")
    if not sf or not tb:
        print("[warn] 有子脚本失败，报告相应派别将标注数据缺失", file=sys.stderr)


if __name__ == "__main__":
    main()
