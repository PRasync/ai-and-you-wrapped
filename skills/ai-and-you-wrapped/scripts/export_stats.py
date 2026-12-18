#!/usr/bin/env python3
"""Count year-in-review stats from an AI chat export, or estimate them from a chat list.

Exact mode (per-message timestamps):
    python3 export_stats.py export.zip --year 2026 --tz Asia/Kolkata > stats.json
    Accepts a Claude export (conversations.json), a ChatGPT export
    (conversations.json or conversations-000.json ...), or a Google Takeout
    Gemini export (My Activity/Gemini Apps/MyActivity.json). Zip or JSON.

Estimate mode (one timestamp per chat, e.g. last-updated time from a chat list):
    python3 export_stats.py --chat-list chats.jsonl --year 2026 --tz Asia/Kolkata
    Each line/item needs "updated_at" (ISO 8601) and optionally "title".

Output: {"source": {...}, "stats": {...}} as JSON. Only counts what the data shows.
"""
import argparse, json, re, sys, zipfile
from datetime import datetime, timezone, timedelta, date

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WANT = re.compile(r"(^|/)(conversations(-\d+)?\.json|MyActivity\.json)$", re.I)


def tzinfo(name):
    if not name or name.upper() == "UTC":
        return timezone.utc
    m = re.fullmatch(r"([+-])(\d{1,2}):?(\d{2})", name)
    if m:
        sign = 1 if m.group(1) == "+" else -1
        return timezone(sign * timedelta(hours=int(m.group(2)), minutes=int(m.group(3))))
    if ZoneInfo is None:
        sys.exit("zoneinfo not available; pass an offset like +05:30")
    return ZoneInfo(name)


def parse_ts(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v, tz=timezone.utc) if v > 0 else None
    s = str(v).replace("Z", "+00:00")
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        # trim fractional seconds beyond 6 digits
        s = re.sub(r"(\.\d{6})\d+", r"\1", s)
        d = datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def words(s):
    return len(str(s).split()) if s else 0


def read_sources(paths):
    for p in paths:
        if p.lower().endswith(".zip"):
            with zipfile.ZipFile(p) as z:
                for n in z.namelist():
                    if WANT.search(n):
                        with z.open(n) as f:
                            yield n, json.load(f)
        else:
            with open(p, encoding="utf-8") as f:
                yield p, json.load(f)


def to_convs(data):
    """Return (vendor, [ {title, msgs:[(datetime, is_user, words)]} ]) or (None, [])."""
    if not isinstance(data, list) or not data:
        return None, []
    a = data[0]
    if isinstance(a, dict) and "chat_messages" in a:  # Claude
        out = []
        for c in data:
            msgs = []
            for m in c.get("chat_messages") or []:
                tx = m.get("text") or " ".join(x.get("text", "") for x in (m.get("content") or []) if x.get("type") == "text")
                msgs.append((parse_ts(m.get("created_at")), m.get("sender") == "human", words(tx)))
            out.append({"title": c.get("name") or "Untitled", "msgs": msgs})
        return "Claude", out
    if isinstance(a, dict) and "mapping" in a:  # ChatGPT
        out = []
        for c in data:
            msgs = []
            for node in (c.get("mapping") or {}).values():
                m = node.get("message")
                if not m or not m.get("author"):
                    continue
                role = m["author"].get("role")
                if role not in ("user", "assistant"):
                    continue
                ct = m.get("content") or {}
                if ct.get("content_type") and "text" not in ct["content_type"]:
                    continue
                if (m.get("metadata") or {}).get("is_visually_hidden_from_conversation"):
                    continue
                tx = " ".join(x for x in (ct.get("parts") or []) if isinstance(x, str))
                if role == "user" and not tx.strip():
                    continue
                msgs.append((parse_ts(m.get("create_time") or c.get("create_time")), role == "user", words(tx)))
            out.append({"title": c.get("title") or "Untitled", "msgs": msgs})
        return "ChatGPT", out
    if isinstance(a, dict) and "time" in a and ("header" in a or "products" in a):  # Gemini Takeout
        by = {}
        for x in data:
            prod = " ".join(x.get("products") or []) + " " + str(x.get("header") or "")
            if not re.search(r"gemini|bard", prod, re.I):
                continue
            t = parse_ts(x.get("time"))
            m = re.search(r"/c/([\w-]+)", x.get("titleUrl") or "")
            cid = m.group(1) if m else "day-" + (t.date().isoformat() if t else "?")
            rq = "".join(d.get("value", "") for d in (x.get("details") or []) if re.search("request", d.get("name", ""), re.I))
            rs = "".join(d.get("value", "") for d in (x.get("details") or []) if re.search("response", d.get("name", ""), re.I))
            if not rq and str(x.get("title", "")).startswith("Prompted "):
                rq = x["title"][9:]
            if not rs and x.get("safeHtmlItem"):
                rs = " ".join(re.sub(r"<[^>]+>", " ", h.get("html", "")) for h in x["safeHtmlItem"])
            conv = by.setdefault(cid, {"title": (rq or "Gemini chat")[:60], "msgs": []})
            conv["msgs"] += [(t, True, words(rq)), (t, False, words(rs))]
        return "Gemini", list(by.values())
    return None, []


def streak(days):
    best = run = 0
    prev = None
    for d in sorted(days):
        run = run + 1 if prev and (d - prev).days == 1 else 1
        best = max(best, run)
        prev = d
    return best


def exact_stats(convs, year, tz):
    days, months, wd, hrs = {}, [0] * 12, [0] * 7, [0] * 24
    chats = msgs = w = turns = 0
    first = longest = None
    for c in convs:
        loc = [(t.astimezone(tz), u, n) for t, u, n in c["msgs"] if t]
        loc = [x for x in loc if x[0].year == year]
        um = [x for x in loc if x[1]]
        if not um:
            continue
        chats += 1
        turns += len(um)
        t0 = min(x[0] for x in um)
        months[t0.month - 1] += 1
        if first is None or t0 < first[0]:
            first = (t0, c["title"])
        if longest is None or len(um) > longest["turns"]:
            longest = {"title": c["title"], "turns": len(um)}
        for t, _, _ in um:
            msgs += 1
            days[t.date()] = days.get(t.date(), 0) + 1
            wd[t.weekday()] += 1
            hrs[t.hour] += 1
        w += sum(n for _, _, n in loc)
    return finish(days, months, wd, hrs, chats, first, extra={
        "messages": msgs, "words": w, "avg_turns": round(turns / chats, 1) if chats else None,
        "longest_chat": longest})


def finish(days, months, wd, hrs, chats, first, extra):
    bd = max(sorted(days.items()), key=lambda kv: kv[1]) if days else None  # earliest date wins ties
    s = {
        "active_days": len(days), "chats": chats, "months": months, "weekdays": wd, "hours": hrs,
        "peak_day": DAYS[wd.index(max(wd))] if any(wd) else None,
        "peak_hour": hrs.index(max(hrs)) if any(hrs) else None,
        "longest_streak": streak(days.keys()),
        "busiest_day": {"date": bd[0].isoformat(), "count": bd[1]} if bd else None,
        "first_entry": {"date": first[0].date().isoformat(), "title": first[1]} if first else None,
    }
    s.update(extra)
    return s


def chatlist_stats(rows, year, tz):
    days, months, wd, hrs = {}, [0] * 12, [0] * 7, [0] * 24
    chats, first = 0, None
    for r in rows:
        t = parse_ts(r.get("updated_at") or r.get("created_at") or r.get("time"))
        if not t:
            continue
        t = t.astimezone(tz)
        if t.year != year:
            continue
        chats += 1
        days[t.date()] = days.get(t.date(), 0) + 1
        months[t.month - 1] += 1
        wd[t.weekday()] += 1
        hrs[t.hour] += 1
        if first is None or t < first[0]:
            first = (t, r.get("title") or "Untitled")
    return finish(days, months, wd, hrs, chats, first, extra={
        "messages": None, "words": None, "avg_turns": None, "longest_chat": None})


def load_rows(path):
    with open(path, encoding="utf-8") as f:
        txt = f.read().strip()
    if txt.startswith("["):
        return json.loads(txt)
    return [json.loads(l) for l in txt.splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="export .zip or .json files")
    ap.add_argument("--chat-list", help="JSON or JSONL list of chats with updated_at (estimate mode)")
    ap.add_argument("--year", type=int, default=datetime.now().year)
    ap.add_argument("--tz", default="UTC", help="IANA zone (Asia/Kolkata) or offset (+05:30)")
    ap.add_argument("--note", default="", help="extra note to show on the book")
    a = ap.parse_args()
    tz = tzinfo(a.tz)
    if a.chat_list:
        rows = load_rows(a.chat_list)
        st = chatlist_stats(rows, a.year, tz)
        note = a.note or f"Estimated from the {st['chats']} chats in your chat list (last-updated time)."
        out = {"source": {"stats": "estimate", "note": note}, "stats": st}
    else:
        if not a.files:
            ap.error("give export files or --chat-list")
        convs, vendor = [], None
        for name, data in read_sources(a.files):
            v, c = to_convs(data)
            if v:
                vendor = v
                convs += c
        if not convs:
            sys.exit("No chats found. Expected conversations.json (Claude/ChatGPT) or MyActivity.json (Gemini, JSON format).")
        st = exact_stats(convs, a.year, tz)
        note = a.note or f"Counted from your {vendor} export."
        out = {"source": {"stats": "export", "note": note, "vendor": vendor}, "stats": st}
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
