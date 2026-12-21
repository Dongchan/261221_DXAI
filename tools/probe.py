import sys, json
sys.path.insert(0, "tools"); from common import *
info, routes = load(sys.argv[1])
byno = {}
for cd, v in info.items(): byno.setdefault(v["no"], []).append(cd)
print("routes", len(routes), "info", len(info))
want = ["11","25","27","34","41","55","73","108","212","301","311","312","316","512","513","514","605","612","618","102","511"]
for no in want:
    for cd in byno.get(no, []):
        st = routes.get(cd, [])
        print("##", no, cd, "간격", info[cd]["interval"], "정류장", len(st))
        print(" ".join("%d.%s" % (s["seq"], s["name"]) for s in st))
