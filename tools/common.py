# 받은 XML을 읽어 노선과 정류장을 만든다.
import os, re, glob, math
import xml.etree.ElementTree as ET
def load(RAW):
    info = {}
    for f in glob.glob(os.path.join(RAW, "routeinfo_*.xml")):
        for it in ET.parse(f).getroot().iter("itemList"):
            g = lambda k: (it.findtext(k) or "").strip()
            info[g("ROUTE_CD")] = {"no": g("ROUTE_NO"), "interval": int(g("ALLO_INTERVAL") or 0), "tp": g("ROUTE_TP")}
    routes = {}
    for f in glob.glob(os.path.join(RAW, "stationall_*.xml")):
        for it in ET.parse(f).getroot().iter("itemList"):
            g = lambda k: (it.findtext(k) or "").strip()
            try: lat, lng = float(g("GPS_LATI")), float(g("GPS_LONG"))
            except ValueError: continue
            routes.setdefault(g("ROUTE_CD"), []).append({"seq": int(g("BUSSTOP_SEQ")), "node": g("BUS_NODE_ID"), "name": g("BUSSTOP_NM"), "en": g("BUSSTOP_ENG_NM"), "lat": lat, "lng": lng})
    for cd in routes: routes[cd].sort(key=lambda s: s["seq"])
    return info, routes
def norm(s): return re.sub(r"[\s\(\)\.,·\-]", "", s)
def dist(a, b):
    R = 6371000; p1, p2 = math.radians(a["lat"]), math.radians(b["lat"])
    x = math.sin((p2-p1)/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(math.radians(b["lng"]-a["lng"])/2)**2
    return 2*R*math.asin(math.sqrt(x))
