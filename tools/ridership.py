# 국토부 노선별 경유 정류장별 이용량(15142057, 합성데이터)에서 결빙 구간 정류장의 평일 승차를 받는다.
# 노선×구마다 부른다. 1분 5회 한도라 13초씩 쉰다. 키는 환경변수에서만 읽는다.
import os, sys, json, time, urllib.request, urllib.parse
RAW = sys.argv[1]; DATE = "20260210"   # 결빙 공지가 없던 겨울 평일(화)
KEY = os.environ["DATA_GO_KR_SERVICE_KEY"]
URL = "https://apis.data.go.kr/1613000/RoutebyStopTripVolume/getDailyRoutebyStopTripVolume"
GU = {"동구": "30110", "중구": "30140", "서구": "30170", "유성구": "30200", "대덕구": "30230"}
def page(rte, sgg, p):
    path = os.path.join(RAW, "vol_%s_%s_%d.json" % (rte, sgg, p))
    if os.path.exists(path): return json.load(open(path, encoding="utf-8"))
    q = urllib.parse.urlencode({"serviceKey": KEY, "pageNo": p, "numOfRows": 1000, "dataType": "JSON", "opr_ymd": DATE, "ctpv_cd": "30", "sgg_cd": sgg, "rte_id": rte})
    for _ in range(3):
        try:
            j = json.loads(urllib.request.urlopen(URL + "?" + q, timeout=60).read().decode("utf-8")); break
        except Exception as e:
            print("retry", type(e).__name__); time.sleep(20); j = None
    time.sleep(13)
    if j is not None: json.dump(j, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    return j
def rows(j):
    if not j or j.get("Error"): return 0, []
    r = j.get("Response") or j.get("response") or j; b = r.get("body", {}) or {}
    it = b.get("items") or {}; rs = it.get("item", []) if isinstance(it, dict) else it
    return int(b.get("totalCount") or 0), ([rs] if isinstance(rs, dict) else rs or [])
if __name__ == "__main__":
    combos = [c.split(":") for c in sys.argv[2:]]
    for rte, gu in combos:
        got, p = [], 1
        while True:
            tot, rs = rows(page(rte, GU[gu], p)); got += rs
            if not rs or len(got) >= tot: break
            p += 1
        print(rte, gu, "rows", len(got), flush=True)
