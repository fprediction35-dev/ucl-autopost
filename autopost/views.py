"""Which teams' videos the channel's viewers watch most: reads the view counts of past YouTube prediction Shorts
and gives the teams whose videos beat the channel's usual views a bonus in autopost/interest.py, so more of what
works goes out, always as new matches (no reuploads).

python -m autopost.views            # refresh data/team_views.json when it is older than config views.every_days
python -m autopost.views --force    # refresh now
python -m autopost.views --dry-run  # print the table, write nothing

Per team: the median views of its prediction videos from the last `views.days` days (videos younger than
`views.min_age_days` are left out, they are still growing), counting only videos where the opponent's own median is
not higher (so a small club does not inherit Galatasaray's views). Bonus = how many times the channel median doubles into
the team's median (2x: +1, 4x: +2, 8x: +3), at most `views.max_bonus`, only for teams with 2+ videos.
Needs the YouTube token's read scope (the same one autopost/winners.py uses for comments). Quota: 1 unit per 50 videos.
"""
import argparse, datetime as dt, json, math, pathlib, re, statistics, sys
import requests
from .platforms import youtube

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTED, OUT = ROOT / "data/posted.json", ROOT / "data/team_views.json"
DEFAULTS = {"days": 90, "min_age_days": 3, "every_days": 7, "max_bonus": 3}
VID = re.compile(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})")


def settings(cfg):
    return {**DEFAULTS, **(cfg.get("views") or {})}


def _when(v):
    s = v.get("youtube_at") or v.get("at") or ""
    try:
        return dt.datetime.fromisoformat(s)
    except ValueError:
        return None


def videos(posted, now, o):
    """(video id, (home key, away key)) for prediction videos in the age window."""
    out = []
    for k, v in posted.items():
        m, t = VID.search(v.get("youtube") or ""), _when(v)
        if not m or not t:
            continue
        age = (now - t).total_seconds() / 86400
        if o["min_age_days"] <= age <= o["days"]:
            p = k.split("|")
            out.append((m.group(1), (f"{p[1]}|{p[2]}", f"{p[3]}|{p[4]}")))
    return out


def fetch(ids):
    tok, views = youtube._token(), {}
    for i in range(0, len(ids), 50):
        r = requests.get(f"{youtube.API}/videos", headers={"Authorization": f"Bearer {tok}"}, timeout=30,
                         params={"part": "statistics", "id": ",".join(ids[i:i + 50]), "maxResults": 50})
        youtube._check(r)
        for it in r.json().get("items", []):  # deleted/private videos are simply missing
            views[it["id"]] = int(it.get("statistics", {}).get("viewCount", 0))
    return views


def table(vids, views, o):
    seen = [(views[v], ts) for v, ts in vids if v in views]
    if not seen:
        return None
    med = statistics.median(n for n, _ in seen)
    per = {}
    for n, (h, a) in seen:
        per.setdefault(h, []).append((n, a))
        per.setdefault(a, []).append((n, h))
    first = {t: statistics.median(n for n, _ in ns) for t, ns in per.items()}
    teams = {}
    for t, ns in sorted(per.items()):
        # a video counts for the team that drew its viewers: not for a small club whose only views came with a bigger one
        own = [n for n, opp in ns if first[opp] <= first[t]]
        m = statistics.median(own) if own else 0
        b = 0
        if len(own) >= 2 and med > 0 and m > med:
            b = min(o["max_bonus"], int(math.log2(m / med)))
        teams[t] = {"videos": len(ns), "counted": len(own), "median": round(m), "bonus": b}
    return {"channel_median": round(med), "videos": len(seen), "teams": teams}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf8"))
    o = settings(cfg)
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=3)))
    old = json.loads(OUT.read_text(encoding="utf8")) if OUT.exists() else {}
    if not (a.force or a.dry_run) and old.get("updated"):
        age = (now.date() - dt.date.fromisoformat(old["updated"])).days
        if age < o["every_days"]:
            print(f"views: updated {age} day(s) ago, next refresh in {o['every_days'] - age}")
            return 0
    vids = videos(json.loads(POSTED.read_text(encoding="utf8")), now, o)
    if not vids:
        print("views: no videos in the window")
        return 0
    t = table(vids, fetch([v for v, _ in vids]), o)
    if not t:
        print("views: no view counts returned")
        return 1
    top = sorted(((d["bonus"], d["median"], k) for k, d in t["teams"].items() if d["bonus"]), reverse=True)
    print(f"views: {t['videos']} videos, channel median {t['channel_median']} views, {len(top)} teams get a bonus")
    for b, m, k in top:
        print(f"  +{b}  {k}  (median {m}, {t['teams'][k]['counted']} of {t['teams'][k]['videos']} videos)")
    if not a.dry_run:
        OUT.write_text(json.dumps({"updated": now.date().isoformat(), **t}, ensure_ascii=False, indent=1, sort_keys=True),
                       encoding="utf8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
