# 모든 노선의 정류장 순서(getStaionByRouteAll 127쪽)와 노선 정보 2쪽을 받는다. 키는 환경변수에서만 읽는다.
import os, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
RAW = sys.argv[1]; KEY = urllib.parse.quote(os.environ["DATA_GO_KR_SERVICE_KEY"], safe="")
B = "https://apis.data.go.kr/6300000/busRouteInfo/"
def one(job):
    ep, p, name = job
    path = os.path.join(RAW, "%s_%d.xml" % (name, p))
    if os.path.exists(path) and os.path.getsize(path) > 2000: return "skip"
    for _ in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(B + ep + "?serviceKey=" + KEY + "&reqPage=%d" % p, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read()
            if b"<itemList>" in b:
                open(path, "wb").write(b); return "ok"
        except Exception as e:
            err = type(e).__name__
    return "fail"
jobs = [("getStaionByRouteAll", p, "stationall") for p in range(1, 128)] + [("getRouteInfoAll", 2, "routeinfo")]
with ThreadPoolExecutor(8) as ex: res = list(ex.map(one, jobs))
print({k: res.count(k) for k in set(res)})
