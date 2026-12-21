#!/usr/bin/env python3
"""Fill the book template with your data and write one self-contained HTML file.

    python3 build_book.py book.json --stats stats.json --out my-wrapped-2026.html

book.json follows references/schema.md. --stats is the output of export_stats.py
(optional; its "stats" and "source" replace those in book.json).
The script trims over-long text so it fits the pages, and prints what it trimmed.
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = {
    "book": os.path.join(HERE, "..", "assets", "book.html"),
    "pack": os.path.join(HERE, "..", "assets", "pack.html"),
}
MARK = re.compile(r'(<script type="application/json" id="book-data">)(.*?)(</script>)', re.S)

LIMITS = {  # path: (max items, {field: max chars})
    "builds": (6, {"name": 28, "what": 70}),
    "topics": (6, {"name": 22, "note": 40}),
    "badges": (3, {"label": 22, "why": 50}),
    "skills_2027": (4, {"name": 28, "why": 60}),
    "quotes": (2, {"text": 140, "from": 40}),
}
warn = []


def cut(s, n, where):
    s = " ".join(str(s or "").split())
    if len(s) > n:
        warn.append(f"trimmed {where} to {n} chars")
        s = s[: n - 1].rstrip() + "…"
    return s


def clean(d):
    d.setdefault("story", {})
    d.setdefault("stats", {})
    d.setdefault("source", {"stats": "none", "note": ""})
    d["vendor"] = cut(d.get("vendor") or "Your AI", 14, "vendor")
    d["name"] = cut(d.get("name") or "", 24, "name")
    s = d["story"]
    s["headline"] = cut(s.get("headline"), 80, "headline")
    s["closing"] = cut(s.get("closing"), 170, "closing")
    for key, (mx, fields) in LIMITS.items():
        items = s.get(key) or []
        if len(items) > mx:
            warn.append(f"kept first {mx} of {len(items)} {key}")
        out = []
        for it in items[:mx]:
            if isinstance(it, str):
                first = next(iter(fields))
                it = {first: it}
            for f, n in fields.items():
                if f in it:
                    it[f] = cut(it[f], n, f"{key}.{f}")
            out.append(it)
        s[key] = out
    for t in s.get("topics", []):
        try:
            t["weight"] = max(1, min(5, int(t.get("weight", 3))))
        except (TypeError, ValueError):
            t["weight"] = 3
    pc = s.get("postcard")
    if pc:
        pc["title"] = cut(pc.get("title"), 40, "postcard.title")
        pc["text"] = cut(pc.get("text"), 170, "postcard.text")
    pb = s.setdefault("playbook", {})
    bets = []
    for b in (pb.get("bets") or [])[:3]:
        b = {"title": b} if isinstance(b, str) else b
        bets.append({"title": cut(b.get("title"), 50, "bet.title"), "why": cut(b.get("why"), 95, "bet.why")})
    pb["bets"] = bets
    for k in ("keep", "stop"):
        pb[k] = [cut(x, 52, k) for x in (pb.get(k) or [])[:3]]
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", help="book.json")
    ap.add_argument("--stats", help="stats.json from export_stats.py")
    ap.add_argument("--variant", choices=sorted(TEMPLATES), default="book",
                    help="book: page-turning field book; pack: card pack with your top 5 cards")
    ap.add_argument("--template", help="custom template path (overrides --variant)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.data, encoding="utf-8") as f:
        d = json.load(f)
    if a.stats:
        with open(a.stats, encoding="utf-8") as f:
            st = json.load(f)
        d["stats"] = st.get("stats", {})
        d["source"] = st.get("source", {})
    d = clean(d)
    with open(a.template or TEMPLATES[a.variant], encoding="utf-8") as f:
        html = f.read()
    if not MARK.search(html):
        sys.exit("Template is missing the book-data script tag.")
    blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = MARK.sub(lambda m: m.group(1) + "\n" + blob + "\n" + m.group(3), html, count=1)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(html)
    for w in warn:
        print("note:", w, file=sys.stderr)
    print(f"wrote {a.out} ({len(html)//1024} KB)")


if __name__ == "__main__":
    main()
