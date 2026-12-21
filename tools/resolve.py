import sys, difflib
sys.path.insert(0, "tools"); from common import *; from notice_ai import PARSED
def match(st, tok):
    t = norm(tok)
    hit = [i for i, s in enumerate(st) if t in norm(s["name"]) or (len(norm(s["name"])) >= 3 and norm(s["name"]) in t)]
    return hit
def resolve(st, seg, maxspan=18):
    if "stops" in seg:
        idx = set(); miss = []
        for tok in seg["stops"]:
            h = match(st, tok)
            if not h: miss.append(tok)
            idx |= set(h)
        return sorted(idx), miss
    A, B = match(st, seg["a"]), match(st, seg["b"])
    if seg.get("loop"):
        A = [i for i in A if norm(st[i]["name"]) == norm(seg["a"])]
        return (list(range(min(A), max(A) + 1)) if len(A) >= 2 and max(A) - min(A) <= maxspan else []), []
    miss = [seg[k] for k, h in (("a", A), ("b", B)) if not h]
    idx = set()
    for i in A:
        cands = [j for j in B if abs(j - i) <= maxspan]
        if cands:
            j = min(cands, key=lambda j: abs(j - i))
            idx |= set(range(min(i, j), max(i, j) + 1))
    return sorted(idx), miss
if __name__ == "__main__":
    info, routes = load(sys.argv[1])
    byno = {v["no"]: cd for cd, v in info.items()}
    for p in PARSED:
        st = routes[byno[p["route"]]]
        for seg in p["segs"]:
            idx, miss = resolve(st, seg)
            print(p["route"], seg, "→", len(idx), "MISS %s" % miss if miss else "")
            print("   ", " ".join("%d.%s" % (st[i]["seq"], st[i]["name"]) for i in idx))
            if miss:
                for m in miss:
                    print("    후보:", difflib.get_close_matches(norm(m), [norm(s["name"]) for s in st], 5, 0.3))
