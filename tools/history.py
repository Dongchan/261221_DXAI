# 지난겨울(2025-12 ~ 2026-02) 결빙 공지 전부와 시간별 날씨를 받아, 노선별로 걸린 날 수와 결빙 조건 단계의 적중을 센다.
import sys, os, re, json, html, urllib.request
from concurrent.futures import ThreadPoolExecutor
RAW = sys.argv[1]
SEQS = [3298, 3299, 3339, 3345, 3368, 3369, 3386, 3401, 3402, 3408, 3444]
def get(url, name):
    p = os.path.join(RAW, name)
    if not os.path.exists(p):
        open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read())
    return open(p, "rb").read().decode("utf-8", "replace")
def text(s):
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", "", s); t = re.sub(r"<br\s*/?>|</p>|</div>|</tr>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t)); t = re.sub(r"[ \t\xa0]+", " ", t); return re.sub(r"\n\s*\n+", "\n", t)
with ThreadPoolExecutor(6) as ex:
    pages = list(ex.map(lambda q: get("https://www.daejeonbus.or.kr/sub0501view.do?boardSeq=%d" % q, "view_%d.html" % q), SEQS))
notices = []
for q, pg in zip(SEQS, pages):
    t = text(pg)
    m = re.search(r"\n\s*([^\n]*(결빙|미운행|운행차질|우회)[^\n]*)\n\s*작성자[^\n]*\n\s*(\d{4}-\d{2}-\d{2})", t)
    title, date = (m.group(1).strip(), m.group(3)) if m else ("?", "?")
    body = t[m.end():] if m else t
    cut = re.search(r"\n\s*(목록|이전글|다음글)", body); body = body[:cut.start()] if cut else body
    routes = set()
    for mm in re.finditer(r"(\d{1,4})번\s*:?\s*([^\n]*)", body):
        if "정상운행" not in mm.group(2): routes.add(mm.group(1))
    notices.append({"seq": q, "title": title, "date": date, "routes": sorted(routes, key=int), "chars": len(body)})
w = json.loads(get("https://archive-api.open-meteo.com/v1/archive?latitude=36.35&longitude=127.385&start_date=2025-11-30&end_date=2026-02-28&hourly=temperature_2m,precipitation,snowfall,relative_humidity_2m&timezone=Asia%2FSeoul", "meteo_winter.json"))["hourly"]
def level(t, pn, p24, wet, rh):
    # predict_ai.MATRIX와 index.html의 level()과 같은 기준
    if (t <= 1 and pn) or (t <= 0 and p24): return 3
    if (t <= 2 and p24) or (t <= 0 and wet): return 2
    if t <= 4 and (wet or rh >= 85): return 1
    return 0
day = {}
P = [x or 0 for x in w["precipitation"]]; SN = [x or 0 for x in w["snowfall"]]; T = w["temperature_2m"]
fz = lambda k: SN[k] > 0 or (P[k] > 0 and T[k] <= 1)   # 언 강수: 눈, 또는 1도 이하에서 내린 비
for i, ts in enumerate(w["time"]):
    if i < 24 or T[i] is None: continue
    l = level(T[i], any(fz(k) for k in range(i-2, i+1)), any(fz(k) for k in range(i-23, i+1)), sum(P[i-23:i+1]) > 0, w["relative_humidity_2m"][i])
    d = ts[:10]; day[d] = max(day.get(d, 0), l)
ndays = sorted({n["date"] for n in notices})
tot = [d for d in day if "2025-12-01" <= d <= "2026-02-28"]
l3 = [d for d in tot if day[d] >= 3]; big = sorted({n["date"] for n in notices if len(n["routes"]) >= 4})
stats = {"winter_days": len(tot), "l3_days": len(l3), "hit": len([d for d in ndays if day.get(d, 0) >= 3]), "total": len(ndays),
         "big_hit": len([d for d in big if day.get(d, 0) >= 3]), "big_total": len(big), "false": len([d for d in l3 if d not in ndays])}
out = {"notices": [dict(n, level=day.get(n["date"], 0)) for n in notices], "notice_days": ndays, "stats": stats}
json.dump(out, open(os.path.join(RAW, "history.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(stats)
