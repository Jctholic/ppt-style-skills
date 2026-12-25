#!/usr/bin/env python3
"""PPT Muse planner. Offline Python 3.9+, no model, template or network required."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    def unique(items):
        data = dict(items)
        if len(data) != len(items):
            raise ValueError(f"{path}: duplicate JSON key")
        return data
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


SCENARIOS, CATALOG, ROUTES = [read(ROOT/"references"/(x+".json")) for x in ("scenarios", "catalog", "routes")]
INDEX = {x["id"]: x for x in CATALOG}
RULES = {r["id"]: r for r in ROUTES}
BASE = {
    "message": ("One claim and its source", "单一观点与出处"),
    "evidence": ("Editable chart with units, uncertainty and source", "可编辑图表，标注单位、不确定性与来源"),
    "compare": ("Side-by-side comparison on a common scale", "按同一尺度并排比较"),
    "inspect": ("Numbered overview with a detail key", "编号总览图与对应说明"),
    "fan": ("Static color range with direct labels", "标注色名的静态色带"),
    "agenda": ("Numbered agenda", "编号议程"),
    "products": ("Aligned product comparison", "对齐的产品对比"),
    "team": ("People and responsibilities in a grid", "人物与职责矩阵"),
    "timeline": ("Chronological list of dated events", "按时间排序的事件表"),
    "quarters": ("Grouped bars with exact values in the original unit", "保留原始单位与数值的簇状柱图"),
    "progress": ("Labeled bars with each denominator", "注明分母的进度条"),
}
AUDIENCES = {
    "decision": ("Lead with the decision or cost and keep the baseline visible.", "先说决策或代价，保留比较基线。"),
    "expert": ("State the method, uncertainty and limits of the claim.", "交代方法、不确定性与结论边界。"),
    "learner": ("Ask for a prediction, pause, then explain the evidence.", "先让听众预测，停顿后解释证据。"),
    "practitioner": ("Demonstrate one task and let the viewer check the result.", "演示一项操作，让听众核对结果。"),
    "general": ("Ground one idea in a concrete, familiar observation.", "通过具体、熟悉的观察讲清一个观点。"),
}


def require(test, message):
    if not test:
        raise ValueError(message)


def string(x):
    return isinstance(x, str) and bool(x.strip()) and all(ord(c) >= 32 for c in x)


def integer(x, low, high):
    return type(x) is int and low <= x <= high


def keys(obj, allowed, where):
    require(isinstance(obj, dict), where+" must be an object")
    extra = obj.keys()-set(allowed.split())
    require(not extra, where+" unknown field(s): "+", ".join(sorted(extra)))


def fits(actual, expected):
    if expected == "ascending-8":
        return (isinstance(actual, list) and len(actual) == 8 and
                all(integer(y, 1000, 9999) for y in actual) and actual == sorted(set(actual)))
    if expected == "year-pair":
        if not isinstance(actual, dict) or set(actual) != {"current","previous","current_year","previous_year"}:
            return False
        for period in ("current", "previous"):
            v = actual.get(period)
            if not (integer(actual.get(period+"_year"), 1000, 9999) and isinstance(v, list) and
                    len(v) == 4 and all(type(n) in (float, int) and math.isfinite(n) and n >= 0 for n in v)):
                return False
        return actual["current_year"] == actual["previous_year"] + 1
    if expected == "five-bases":
        return isinstance(actual, list) and len(actual) == 5 and all(string(v) for v in actual)
    if expected == "five-percent":
        return isinstance(actual, list) and len(actual) == 5 and all(integer(v, 0, 99) for v in actual)
    if type(expected) is int and isinstance(actual, list):
        return len(actual) == expected and all(string(x) for x in actual)
    return type(actual) is type(expected) and actual == expected


def split_time(weights, seconds):
    """Use largest remainders with a one-second floor, deterministic ties."""
    floor = int(min(weights)*seconds < sum(weights))
    rest = seconds - floor*len(weights)
    dm = [divmod(rest*w, sum(weights)) for w in weights]
    result = [q+floor for q, _ in dm]
    for i in sorted(range(len(dm)), key=lambda i: -dm[i][1])[:seconds-sum(result)]:
        result[i] += 1
    return result


def choose(groups, spare, limit):
    """Maximize combined fit within both budgets. Each block stays indivisible."""
    states = {(0, 0): (0, [])}
    for group in groups:
        nxt = {}
        for (used, count), (score, seq) in states.items():
            for opt in [None] + group:
                cost = used + (opt["pages"]-1 if opt else 0)
                n = count + int(bool(opt))
                total = score + (opt["score"] if opt else 0)
                if cost <= spare and n <= limit and total > nxt.get((cost, n), (-1,))[0]:
                    nxt[cost, n] = (total, seq+[opt])
        states = nxt
    return max(states.items(), key=lambda x: (x[1][0], -x[0][0]))[1][1]


def candidates(row, audience, lang, mode, morph):
    ok, skipped = [], []
    def say(en, zh):
        return (en, zh)[lang]
    for rule in ROUTES:
        if rule["intent"] != row["intent"]:
            continue
        name = rule["id"]
        deck, = INDEX[name]["decks"]
        reasons = []
        if row["gaps"]:
            reasons.append(say("missing evidence", "待补材料"))
        if mode == "static":
            reasons.append(say("static delivery", "静态交付"))
        if deck["morph"] and not morph:
            reasons.append(say("Morph unavailable", "不支持平滑切换"))
        if deck["links"] and mode != "interactive":
            reasons.append(say("requires presenter-controlled links", "需要讲者控制内部跳转"))
        if row["seconds"] < rule["min_seconds"]:
            reasons.append(say("allow at least ", "至少预留 ")+str(rule["min_seconds"])+"s")
        for key, target in rule["requires"].items():
            if not fits(row["facts"].get(key), target):
                reasons.append(say("requires ", "需要 ")+key+"="+str(target))
        if row["intent"] == "progress" and "items" in row["facts"] and not fits(row["facts"]["items"], 5):
            reasons.append(say("requires five stages","需要五个阶段"))
        if reasons:
            skipped.append(dict(id=name, reasons=reasons))
            continue
        affinity = audience in rule["preferred"]
        score = 20 + 10*affinity + 20*(row["prefer"] == name) + row["priority"]*15
        score += min(5, row["seconds"]//rule["min_seconds"])
        why = rule["why"][lang]
        if row["prefer"] == name:
            why += say(" Matches the requested style.", " 符合指定风格。")
        if affinity:
            why += " "+AUDIENCES[audience][lang]
        ok.append(dict(id=name, pages=deck["pages"], score=score, reason=why,
                       method=rule["method"], template=None if rule["method"] == "generator" else deck["path"],
                       links=rule["links"], morph=deck["morph"]))
    return ok, skipped


def navigation(kind, start, end, total):
    after = end+1 if end < total else None
    edges, add = [], []
    if kind == "return":
        for i in range(start+1, end+1):
            edges.extend([[start, i], [i, start]])
        if after:
            add = [[start, after]]
    elif kind == "tabs":
        edges = [[i,j] for i in range(start,end+1) for j in range(start,end+1)]
        if after:
            add = [[i,after] for i in range(start,end+1)]
    return dict(entry=start, next=after, internal_links=edges, exits_to_add=add)


def build(b):
    keys(b, "topic audience goal scenario audience_type seconds language mode allow_morph max_slides "
         "motion_budget sources sections order design example", "brief")
    for f in ("topic","audience","goal","scenario"):
        require(string(b.get(f)), "missing "+f)
    require(b["scenario"] in SCENARIOS, "scenario must be one of "+", ".join(SCENARIOS))
    sc = SCENARIOS[b["scenario"]]
    lang = b.get("language","en")
    require(lang in ("zh","en"), "language must be zh or en")
    cn = int(lang == "zh")
    def say(en, zh):
        return (en, zh)[cn]
    who = b.get("audience_type",sc["audience_type"])
    require(who in AUDIENCES, "invalid audience_type")
    mode = b.get("mode","linear")
    require(mode in ("linear","interactive","static"), "invalid mode")
    morph = b.get("allow_morph",False)
    require(type(morph) is bool and type(b.get("example",False)) is bool, "expected boolean flags")
    morph = morph and mode != "static"
    cap = b.get("motion_budget", 1 if who in ("expert","decision") else 2)
    require(integer(cap,0,100), "motion_budget outside 0..100")
    if mode == "static":
        cap = 0
    sources = b.get("sources",{})
    require(isinstance(sources,dict) and all(string(k) and string(v) for k,v in sources.items()), "invalid sources")
    defs = {k:(w, (en,zh)[cn]) for k,w,en,zh in sc["sections"]}
    inputs = b.get("sections",{})
    order = b.get("order", list(defs))
    require(isinstance(order,list) and 1 <= len(order) <= 100 and all(string(x) for x in order)
            and len(set(order))==len(order), "order must contain 1..100 unique section IDs")
    require(isinstance(inputs,dict) and set(inputs) <= set(order),
            "section omitted or unknown, include every supplied section in order")
    seconds = b.get("seconds")
    pages = b.get("max_slides", len(order)+8)
    require(integer(seconds,len(order),86400), "seconds must allow at least one second per section, maximum 86400")
    require(integer(pages,len(order),1000), "max_slides too small. Consolidate sections explicitly in order.")
    design = b.get("design",say("16:9, one heading scale, one accent and consistent source labels.",
                               "16:9，统一标题层级、强调色和来源标注。"))
    require(string(design), "invalid design")
    rows = []
    for key in order:
        src = inputs.get(key,{})
        keys(src,"headline takeaway refs cue intent facts prefer priority weight question",key)
        for f in ("headline","takeaway","cue","question"):
            require(f not in src or string(src[f]), key+" invalid "+f)
        question = src.get("question",defs.get(key, (10,None))[1])
        require(string(question),key+" needs a question")
        refs = src.get("refs",[])
        require(isinstance(refs,list) and all(string(r) and r in sources for r in refs), key+" unknown source")
        gaps = [f for f in ("headline","takeaway","refs") if not src.get(f)]
        weight = src.get("weight",defs.get(key,(10,None))[0])
        priority = src.get("priority",1)
        require(integer(weight,1,1000) and integer(priority,0,3), key+" invalid weight or priority")
        intent = src.get("intent","message")
        require(intent in BASE, key+" unknown intent")
        prefer = src.get("prefer")
        require(prefer is None or (prefer in RULES and RULES[prefer]["intent"]==intent),
                key+" preferred skill needs a matching reviewed route")
        facts = src.get("facts",{})
        keys(facts,"items years images panorama image_type aligned cutouts portraits horizontal focus_points "
             "full_body metric unit series values denominators",key+" facts")
        rows.append(dict(key=key, question=question, headline=src.get("headline",question),
                         takeaway=src.get("takeaway",""), cues=src.get("cue",question), refs=refs,
                         intent=intent, facts=facts, gaps=gaps, weight=weight, priority=priority,
                         prefer=prefer, fallback=BASE[intent][cn]))
    groups = []
    offset = 0
    for row,t in zip(rows,split_time([r["weight"] for r in rows],seconds)):
        row.update(seconds=t, start=offset, end=offset+t)
        offset += t
        group, row["rejected"] = candidates(row,who,cn,mode,morph)
        groups.append(group)
    chosen = choose(groups,pages-len(rows),cap)
    total = sum(o["pages"] if o else 1 for o in chosen)
    cursor = 1
    for row, group, opt in zip(rows,groups,chosen):
        for alt in group:
            if alt != opt:
                reason = say("lower fit or outside deck budget","匹配度较低或超过整套预算")
                row["rejected"].append(dict(id=alt["id"],reasons=[reason]))
        if opt is None:
            reason = (say("Resolve the missing content first.","先补齐材料。") if row["gaps"] else
                      say("Keep the full evidence visible.","保留完整信息，便于核对。"))
            opt = dict(id=None,pages=1,method="basic",morph=False,links=None,reason=reason)
        end = cursor + opt["pages"] - 1
        row.update(selection=opt, pages=[cursor,end], flow=navigation(opt["links"],cursor,end,total))
        cursor = end + 1
    return dict(version=1, brief_sha256=sha256(encode(b)).hexdigest(), example=b.get("example",False),
                scenario=b["scenario"], name=sc["zh" if cn else "name"], language=lang,
                topic=b["topic"], audience=b["audience"], goal=b["goal"], audience_type=who,
                direction=AUDIENCES[who][cn], design=design, mode=mode, allow_morph=morph,
                seconds=seconds, max_slides=pages, slides=total, motion_budget=cap, motions=sum(map(bool,chosen)),
                sources=sources, sections=rows)


def clock(s):
    return f"{s//60:02}:{s%60:02}"


def md(value):
    return re.sub(r"([\\`*_{}\[\]<>|])",r"\\\1",value)


def storyboard(p):
    cn = p["language"] == "zh"
    def say(en, zh):
        return zh if cn else en
    rows = [f"# {md(p['topic'])}", ""]
    if p["example"]:
        rows += [say("> Fictional planning exercise. All data and asset descriptions are illustrative.",
                     "> 虚构演练，数据与素材描述仅供示范。"),""]
    rows += [f"**{p['name']}** · {clock(p['seconds'])} · {p['slides']} {say('slides','页')} · {p['mode']}",
             "", "**"+say("Audience","受众")+"**  "+md(p["audience"]), "",
             "**"+say("Goal","目标")+"**  "+md(p["goal"]), "",p["direction"]+" "+md(p["design"]), "",
             say("| Time | Slides | Point | Treatment |","| 时间 | 页码 | 要点 | 呈现 |"),"|---|---|---|---|"]
    detail = []
    methods = {"basic":say("Basic layout","基础版式"),"partial":say("Partial adapter","仅局部可换"),
               "generator":say("Generator","参数生成"),"adapter":say("Template adapter","模板替换"),
               "manual":say("Manual layout","手动编辑")}
    for i,r in enumerate(p["sections"],1):
        a,b = r["pages"]
        pages = str(a) if a == b else f"{a}–{b}"
        opt = r["selection"]
        name = INDEX[opt["id"]]["zh" if cn else "en"] if opt["id"] else r["fallback"]
        rows.append(f"| {clock(r['start'])}–{clock(r['end'])} | {pages} | {md(r['headline'])} | {md(name)} |")
        detail += ["",f"## {i}. {md(r['headline'])}","",md(r["takeaway"] or r["question"]),"",
                   "- **"+say("Speaker","讲者")+"**  "+md(r["cues"]),
                   "- **"+say("Sources","依据")+"**  "+(", ".join(map(md,r["refs"])) or "—"),
                   "- **"+methods[opt["method"]]+"**  "+(("`"+opt["id"]+"` ") if opt["id"] else "")+opt["reason"]]
        if r["seconds"] < 10:
            detail += ["- "+say("Short slot. Rehearse or combine points.", "时间较短，请试讲或合并要点。")]
        if r["gaps"]:
            detail += ["- **"+say("Needed","待补")+"**  "+", ".join(r["gaps"])+" · "+md(r["question"])]
        if opt["id"]:
            detail += ["- **"+say("Fallback","备用")+"**  "+r["fallback"]]
        flow = r["flow"]
        if flow["internal_links"]:
            detail += ["- "+say("Verify internal links","核验内部链接")+f" × {len(flow['internal_links'])}"]
        if flow["exits_to_add"]:
            detail += ["- **"+say("Add exits before assembly","组装前需新增出口")+"**  "+
                       ", ".join(f"{a} → {b}" for a,b in flow["exits_to_add"])]
        for skip in r["rejected"]:
            detail += ["- "+say("Skipped","未选")+" `"+skip["id"]+"` · "+", ".join(skip["reasons"])]
    return "\n".join(rows+detail+["","## "+say("Source register","材料清单"),""]+
        [f"- **{md(k)}**  {md(v)}" for k,v in p["sources"].items()]+["",
        say("Planning only. Verify supplied files, credits, text fit, data, links and playback in the target application.",
            "这是制作计划。实际制作时需核查源文件、署名、排版、数据、跳转并在目标软件中试播。"),""])


def outputs(p):
    return {"plan.json":encode(p), "storyboard.md":storyboard(p).encode()}


def search(query, role=None):
    words = query.casefold().split()
    require(words,"empty query")
    matches = []
    for item in CATALOG:
        if role and role != item["role"]:
            continue
        fields = [item[k].casefold() for k in ("id","en","zh","description","summary")]
        scores = [max((5-i for i,s in enumerate(fields) if w in s),default=0) for w in words]
        if all(scores):
            matches.append((sum(scores),item))
    return [v for _,v in sorted(matches,key=lambda t:(-t[0],t[1]["id"]))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmd = parser.add_subparsers(dest="action",required=True)
    s = cmd.add_parser("search")
    s.add_argument("query")
    s.add_argument("--role",choices=["cover","agenda","content"])
    for name in ("plan","check"):
        sub = cmd.add_parser(name)
        sub.add_argument("brief",type=Path)
        sub.add_argument("directory",type=Path)
    args = parser.parse_args()
    try:
        if args.action == "search":
            for item in search(args.query,args.role):
                status = RULES.get(item["id"],{}).get("intent","review manually")
                print(f"{item['id']}  [{status}]  {item['en']} · {item['zh']}")
            return
        p = build(read(args.brief))
        files = outputs(p)
        dest = args.directory
        if args.action == "plan":
            dest.mkdir(parents=True,exist_ok=True)
            require(not any(dest.iterdir()),"choose a new or empty output directory")
            for name,data in files.items():
                with (dest/name).open("xb") as f:
                    f.write(data)
        else:
            for name,data in files.items():
                require((dest/name).read_bytes() == data, "stale or edited "+name)
        print(f"{p['name']} | {p['slides']} slides | {clock(p['seconds'])} | effects: {p['motions']} | "
              f"{sum(bool(r['gaps']) for r in p['sections'])} incomplete sections")
    except (ValueError,TypeError,OSError,OverflowError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
