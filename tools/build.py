# data/app.json을 만든다. 입력: 오늘 받은 원자료(RAW)와 AI가 읽은 공지(notice_ai.py), AI 예측(predict_ai.py).
import sys, json, os, re, urllib.request
sys.path.insert(0, "tools"); from common import *; from notice_ai import PARSED, SLOT; from resolve import resolve
RAW = sys.argv[1]
info, routes = load(RAW)
byno = {v["no"]: cd for cd, v in info.items()}
# 구 경계
sgg = json.load(open(os.path.join(RAW, "sgg.json"), encoding="utf-8"))
GU = []
for f in sgg["features"]:
    pr = f["properties"]
    if not str(pr["code"]).startswith("25"): continue
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    rings = [[[round(x, 4), round(y, 4)] for x, y in p[0][::2]] for p in polys]
    GU.append({"ko": pr["name"], "en": pr["name_eng"], "rings": rings})
def inring(x, y, r):
    c = False; j = len(r) - 1
    for i in range(len(r)):
        if (r[i][1] > y) != (r[j][1] > y) and x < (r[j][0]-r[i][0])*(y-r[i][1])/(r[j][1]-r[i][1])+r[i][0]: c = not c
        j = i
    return c
def gu_of(s):
    for g in GU:
        if any(inring(s["lng"], s["lat"], r) for r in g["rings"]): return g["ko"]
    return min(GU, key=lambda g: min((s["lng"]-x)**2+(s["lat"]-y)**2 for r in g["rings"] for x, y in r))["ko"]
# 정류장 색인
nodes = {}
for cd, st in routes.items():
    if cd not in info: continue
    for s in st:
        n = nodes.setdefault(s["node"], {"node": s["node"], "name": s["name"], "en": s["en"], "lat": s["lat"], "lng": s["lng"], "routes": set()})
        n["routes"].add(info[cd]["no"])
# 공지 → 정류장
affected = {p["route"] for p in PARSED}
skipped_nodes = set(); segs = []
for p in PARSED:
    st = routes[byno[p["route"]]]
    for seg in p["segs"]:
        idx, miss = resolve(st, seg)
        assert idx and not miss, (p["route"], seg)
        runs = [[idx[0]]]
        for i in idx[1:]:
            (runs[-1].append(i) if i == runs[-1][-1] + 1 else runs.append([i]))
        ss = [st[i] for i in idx]
        skipped_nodes |= {s["node"] for s in ss}
        segs.append({"route": p["route"], "stops": ss, "path": [[st[i]["lat"], st[i]["lng"]] for i in max(runs, key=len)]})
# 고도(Open-Meteo, 키 없음)
ele_path = os.path.join(RAW, "elevation.json")
ele = json.load(open(ele_path)) if os.path.exists(ele_path) else {}
need = [n for n in skipped_nodes if n not in ele]
for k in range(0, len(need), 90):
    part = need[k:k+90]
    u = "https://api.open-meteo.com/v1/elevation?latitude=%s&longitude=%s" % (",".join(str(nodes[n]["lat"]) for n in part), ",".join(str(nodes[n]["lng"]) for n in part))
    r = json.load(urllib.request.urlopen(u, timeout=30))
    for n, e in zip(part, r["elevation"]): ele[n] = e
json.dump(ele, open(ele_path, "w"))
# 구간 묶기(정류장이 겹치는 것끼리)
groups = []
for sg in segs:
    ns = {s["node"] for s in sg["stops"]}
    hit = [g for g in groups if g["nodes"] & ns]
    g = {"nodes": set(ns), "segs": [sg]}
    for h in hit:
        g["nodes"] |= h["nodes"]; g["segs"] += h["segs"]; groups.remove(h)
    groups.append(g)
# 공지의 시각 묶음마다 노선이 걸렸는지
txt = open(os.path.join(RAW, "notice_3444.txt"), encoding="utf-8").read()
body = txt[txt.index("(10시 30분)"):]
body = body[:re.search(r"\n\s*(목록|이전글|다음글|첨부)", body).start()] if re.search(r"\n\s*(목록|이전글|다음글|첨부)", body) else body
slots = re.split(r"\((\d+시 \d+분)\)", body)[1:]
slot_routes = {}
for t, blk in zip(slots[0::2], slots[1::2]):
    rs = set()
    for m in re.finditer(r"-\s*(\d+)번\s*:?\s*([^\n]*)", blk):
        if "정상운행" not in m.group(2): rs.add(m.group(1))
    slot_routes[t] = sorted(rs, key=int)
noon = body[body.index("(12시 00분)"):body.index("(13시 00분)")].strip()
from predict_ai import SECTION_AI, MATRIX, MODEL_NOTE
HIST = json.load(open(os.path.join(RAW, "history.json"), encoding="utf-8"))
sections = []
for g in sorted(groups, key=lambda g: -len(g["nodes"])):
    sg0 = max(g["segs"], key=lambda s: len(s["path"]))
    st = [nodes[n] for n in g["nodes"]]
    es = [ele[n] for n in g["nodes"]]
    rts = sorted({s["route"] for s in g["segs"]}, key=int)
    a, b = sg0["stops"][0], sg0["stops"][-1]
    # 이름: 경로의 양 끝
    pa = min(sg0["stops"], key=lambda s: (s["lat"]-sg0["path"][0][0])**2+(s["lng"]-sg0["path"][0][1])**2)
    pb = min(sg0["stops"], key=lambda s: (s["lat"]-sg0["path"][-1][0])**2+(s["lng"]-sg0["path"][-1][1])**2)
    name = pa["name"] if pa["name"] == pb["name"] else pa["name"] + " ~ " + pb["name"]
    en = pa["en"] if pa["en"] == pb["en"] else pa["en"] + " – " + pb["en"]
    gus = [gu_of(s) for s in st]
    sid = "S%02d" % (len(sections) + 1)
    sec = {"id": sid, "name": name, "en": en, "gu": max(set(gus), key=gus.count), "routes": rts, "path": sg0["path"],
           "center": [sum(s["lat"] for s in st)/len(st), sum(s["lng"] for s in st)/len(st)],
           "n_stops": len(st), "ele_min": round(min(es)), "ele_max": round(max(es)),
           "days": sum(1 for n in HIST["notices"] if set(rts) & set(n["routes"])), "days_total": len(HIST["notices"]),
           "slots": sum(1 for t, rs in slot_routes.items() if set(rts) & set(rs)), "slots_total": len(slot_routes)}
    ai = SECTION_AI[sid]
    sec["auto_name"] = name; sec["name"] = ai["name"]; sec["en"] = ai["en"]
    sec["ai"] = {k: ai[k] for k in ("v", "tag", "tag_en")}
    sections.append(sec)
# 대신 탈 곳
skipped_names = {norm(nodes[n]["name"]) for n in skipped_nodes}   # 공지는 이름으로 적으므로 같은 이름의 건너편 정류장도 권하지 않는다
cand = [n for n in nodes.values() if n["node"] not in skipped_nodes and norm(n["name"]) not in skipped_names and (n["routes"] - affected)]
stops_out = []
for p in PARSED:
    st = routes[byno[p["route"]]]
    seen = set()
    for seg in p["segs"]:
        idx, _ = resolve(st, seg)
        for i in idx:
            s = st[i]
            if s["node"] in seen: continue
            seen.add(s["node"])
            near = sorted(((dist(s, c), c) for c in cand if abs(c["lat"]-s["lat"]) < 0.01 and abs(c["lng"]-s["lng"]) < 0.012), key=lambda x: x[0])
            alts = []
            for d, c in near:
                if d > 800: break
                same = next((a for a in alts if a["name"] == c["name"]), None)
                if same:  # 건너편 정류장: 노선만 합친다
                    same["_r"] |= c["routes"] - affected; same["both"] = True; continue
                if len(alts) >= 2: continue
                alts.append({"node": c["node"], "name": c["name"], "en": c["en"], "lat": c["lat"], "lng": c["lng"], "m": round(d), "_r": set(c["routes"] - affected)})
            for a in alts:
                rs = sorted(a.pop("_r"), key=lambda r: (info[byno[r]]["interval"] or 999) if r in byno else 999)[:6]
                a["routes"] = [{"no": r, "interval": info[byno[r]]["interval"] if r in byno else None} for r in rs]
            sec = next(x["id"] for x in sections for g in groups if s["node"] in g["nodes"] and x["n_stops"] == len(g["nodes"]) and abs(x["center"][0] - sum(nodes[n]["lat"] for n in g["nodes"])/len(g["nodes"])) < 1e-9)
            stops_out.append({"node": s["node"], "name": s["name"], "en": s["en"], "lat": s["lat"], "lng": s["lng"], "gu": gu_of(s), "route": p["route"],
                              "interval": info[byno[p["route"]]]["interval"], "raw": p["raw"], "note": p.get("note", ""), "section": sec, "ele": round(ele[s["node"]]), "alts": alts})
# 출퇴근 승차(국토부 15142057, 합성데이터, 2026-02-10 화요일). 받은 파일이 있으면 붙인다.
import glob
vol = {}
for f in glob.glob(os.path.join(RAW, "vol_*.json")):
    j = json.load(open(f, encoding="utf-8"))
    if not j or j.get("Error"): continue
    r = j.get("Response") or j.get("response") or j
    it = (r.get("body", {}) or {}).get("items") or {}
    rs = it.get("item", []) if isinstance(it, dict) else it
    for x in ([rs] if isinstance(rs, dict) else rs or []):
        v = vol.setdefault((x["rte_id"], str(x["sttn_id"])), [0, 0])
        v[0] += int(x.get("ride_nope") or 0)
        if str(x.get("tzon")) in ("07", "08", "09", "17", "18", "19"): v[1] += int(x.get("ride_nope") or 0)
if vol:
    for sec in sections: sec["daily"] = 0; sec["commute"] = 0; sec["pairs"] = 0; sec["pairs_found"] = 0
    for s in stops_out:
        sec = next(x for x in sections if x["id"] == s["section"]); sec["pairs"] += 1
        v = vol.get((byno[s["route"]], s["node"]))
        if v: sec["daily"] += v[0]; sec["commute"] += v[1]; sec["pairs_found"] += 1
    for i, sec in enumerate(sorted(sections, key=lambda x: -x["commute"])[:3]): sec["rank"] = i + 1
    for sec in sorted(sections, key=lambda x: -x["commute"]): print("승차", sec["id"], sec["name"], "출퇴근", sec["commute"], "하루", sec["daily"], "찾은 쌍", sec["pairs_found"], "/", sec["pairs"])
out = {"built": "2026-12-21", "slot": SLOT, "notice": {"title": "도로결빙에 따른 미운행구간 알림(2026.2.24)", "url": "https://www.daejeonbus.or.kr/sub0501view.do?boardSeq=3444", "noon": noon, "chars": len(body), "slot_routes": slot_routes},
       "parsed": [{"route": p["route"], "raw": p["raw"], "note": p.get("note", "")} for p in PARSED],
       "gu": GU, "sections": sections, "stops": stops_out, "matrix": MATRIX, "model_note": MODEL_NOTE, "history": {"stats": HIST["stats"], "notices": [{"seq": n["seq"], "date": n["date"], "n": len(n["routes"]), "level": n["level"]} for n in HIST["notices"]]}}
json.dump(out, open("data/app.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
open("data/app.js", "w", encoding="utf-8", newline="\n").write("window.APP_DATA=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";")
print("stops", len(stops_out), "nodes", len(skipped_nodes), "sections", len(sections), "noalt", sum(1 for s in stops_out if not s["alts"]), "within500", sum(1 for s in stops_out if s["alts"] and s["alts"][0]["m"] <= 500), "size", os.path.getsize("data/app.json"))
print("slots", {t: len(r) for t, r in slot_routes.items()})
for s in sections: print(s["id"], s["gu"], "|", s["name"], "|", s["en"], "| 노선", ",".join(s["routes"]), "| 정류장", s["n_stops"], "| 고도", s["ele_min"], "~", s["ele_max"], "| 시각묶음", s["slots"], "/", s["slots_total"], "| 지난겨울", s["days"], "일", "| auto", s["auto_name"], "| v", s["ai"]["v"])
