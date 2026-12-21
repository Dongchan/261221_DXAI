# 자료 받기. 키는 환경변수 DATA_GO_KR_SERVICE_KEY에서만 읽고 출력·저장하지 않는다.
import os, sys, json, urllib.request, urllib.parse, re, html
RAW = sys.argv[1]
os.makedirs(RAW, exist_ok=True)
KEY = os.environ.get("DATA_GO_KR_SERVICE_KEY", "")
def get(url, name, enc="utf-8"):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        b = urllib.request.urlopen(req, timeout=40).read()
    except Exception as e:
        print(name, "ERR", type(e).__name__, str(e)[:80].replace(KEY, "***") if KEY else str(e)[:80]); return None
    open(os.path.join(RAW, name), "wb").write(b)
    print(name, len(b)); return b
what = sys.argv[2]
B = "https://apis.data.go.kr/6300000/busRouteInfo/"
if what == "base":
    get("https://www.daejeonbus.or.kr/sub0501view.do?boardSeq=3444", "notice_3444.html")
    get(B + "getRouteInfoAll?serviceKey=" + urllib.parse.quote(KEY, safe="") + "&reqPage=1", "routeinfo_1.xml")
    get(B + "getStaionByRouteAll?serviceKey=" + urllib.parse.quote(KEY, safe="") + "&reqPage=1", "stationall_1.xml")
    get("https://archive-api.open-meteo.com/v1/archive?latitude=36.35&longitude=127.385&start_date=2026-02-22&end_date=2026-02-24&hourly=temperature_2m,precipitation,snowfall,relative_humidity_2m&timezone=Asia%2FSeoul", "meteo_20260224.json")
    get("https://api.open-meteo.com/v1/forecast?latitude=36.35&longitude=127.385&hourly=temperature_2m,precipitation,snowfall,relative_humidity_2m&past_days=1&forecast_days=2&timezone=Asia%2FSeoul", "meteo_now.json")
elif what == "pages":
    for p in range(int(sys.argv[3]), int(sys.argv[4]) + 1):
        get(B + sys.argv[5] + "?serviceKey=" + urllib.parse.quote(KEY, safe="") + "&reqPage=%d" % p, "%s_%d.xml" % (sys.argv[6], p))
