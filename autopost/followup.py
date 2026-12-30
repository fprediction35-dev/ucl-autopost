"""After the real match: a short "Tahminimiz tuttu mu?" (was our prediction right?) video on YouTube, with the real score,
the score the prediction video simulated, the model's verdict, and the viewers who guessed it in the comments.
It gives people who commented a reason to come back and to subscribe for the next match.

python -m autopost.followup                 # post follow-ups for matches autopost/winners.py has announced (config "followup")
python -m autopost.followup --dry-run       # render them and print the captions, upload nothing
python -m autopost.followup --dry-run --match arsenal   # only matches whose id contains this text

Source: data/winners.json rows written by autopost/winners.py (real result, the exact-score guessers, the video's
language). The upload goes out after the slot's prediction video (see .github/workflows/daily.yml), at most
followup.per_day a day, strongest matches first, so YouTube's daily upload limit stays for the predictions.
"""
import argparse, datetime as dt, json, pathlib, subprocess, sys, zlib
from zoneinfo import ZoneInfo
from . import interest, leagues, teams, winners
from .captions import tag
from .i18n import COMP_NAME, COMP_TAGS, GENERIC_TAGS
from .platforms import youtube

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTED, DONE = ROOT / "data/posted.json", ROOT / "data/winners.json"

# on-screen text and captions; languages without an entry use English
TXT = {
    "tr": dict(title="TAHMİNİMİZ TUTTU MU?", model="MODELİN TAHMİNİ", real="GERÇEK SKOR", exact="TAM SKOR!", winner="KAZANANI BİLDİ",
               wrong="BU SEFER YANILDI", right="SKORU TAM BİLENLER", more="+{n} kişi daha", nobody="Kimse tam skoru bilemedi",
               sub="ABONE OL", next="Sıradaki maçın tahmini kanalda", yt_title="{m} | Tahminimiz tuttu mu?",
               pred_link="Maç öncesi tahmin videosu: {l}",
               subscribe="🔔 Abone ol: her büyük maçın tahmini maçtan önce, sonucu maçtan sonra burada",
               comment="Sıradaki maçların tahmin videoları kanalda: skorunu yaz, maçtan sonra tam bilenleri açıklıyorum 🏆",
               playlist="Tahminimiz Tuttu mu?", tags=["maçsonucu", "skortahmini"],
               disc="Maç öncesi tahmin, gerçek sonuçlar ve Elo tabanlı modelle yapılan bir simülasyondu."),
    "it": dict(title="IL NOSTRO PRONOSTICO ERA GIUSTO?", model="PRONOSTICO DEL MODELLO", real="RISULTATO REALE", exact="RISULTATO ESATTO!", winner="VINCENTE GIUSTO",
               wrong="QUESTA VOLTA HA SBAGLIATO", right="HANNO INDOVINATO IL RISULTATO", more="+{n} altri", nobody="Nessuno ha indovinato il risultato esatto",
               sub="ISCRIVITI", next="Il pronostico della prossima partita è sul canale", yt_title="{m} | Il nostro pronostico era giusto?",
               pred_link="Video del pronostico prima della partita: {l}",
               subscribe="🔔 Iscriviti: ogni big match pronosticato prima del fischio d'inizio e verificato dopo la partita",
               comment="Scrivi il tuo risultato sotto il video della prossima partita 👇 Dopo la partita nomino chi l'ha indovinato 🏆",
               playlist="Il Nostro Pronostico Era Giusto?", tags=["risultato", "pronosticocalcio"],
               disc="Il pronostico pre-partita era una simulazione basata su risultati reali e un modello Elo."),
    "en": dict(title="WAS OUR PREDICTION RIGHT?", model="MODEL'S PREDICTION", real="REAL SCORE", exact="EXACT SCORE!", winner="RIGHT WINNER",
               wrong="WRONG THIS TIME", right="GUESSED THE EXACT SCORE", more="+{n} more", nobody="Nobody got the exact score",
               sub="SUBSCRIBE", next="The next match's prediction is on the channel", yt_title="{m} | Was our prediction right?",
               pred_link="Prediction video before the match: {l}",
               subscribe="🔔 Subscribe: every big match predicted before kick-off, checked after the final whistle",
               comment="Write your score for the next match under its video 👇 After the match I name everyone who guessed it 🏆",
               playlist="Was Our Prediction Right?", tags=["result", "scoreprediction"],
               disc="The pre-match prediction was a simulation from real results and an Elo-based model."),
}


def fixture(k, row):
    p = k.split("|")
    return {"comp": p[0], "h": "|".join(p[1:3]), "a": "|".join(p[3:5]), "date": row.get("date", "")}


def record_line(lang, done, k):
    """the model's running record over the last 20 announced matches up to this one (as in the winners reply)"""
    rows = sorted(((kk, d) for kk, d in done.items() if d.get("date", "") <= done[k].get("date", "")), key=lambda kv: kv[1].get("date", ""))
    recent = [d["model"] for _, d in rows[-20:] if d.get("model")]
    if len(recent) < 5:
        return None
    T = winners.TXT.get(lang, winners.TXT["en"])
    return T["record"].format(k=sum(1 for x in recent if x != "wrong"), n=len(recent)).rstrip(".")


def setup(k, row, done, cfg, posted=None):
    f = fixture(k, row)
    # one-language channel (config "language"): the follow-up is in that language even when the prediction video was not
    lang = leagues.lang(f) if cfg.get("language") else (row.get("lang") or "tr")
    L = TXT.get(lang, TXT["en"])
    names = row.get("names") or [f["h"].split("|")[0].title(), f["a"].split("|")[0].title()]
    home, away = (teams.info(key, n, lang) for key, n in ((f["h"], names[0]), (f["a"], names[1])))
    real = [int(x) for x in row["result"].split("-")]
    sim = winners.SCORE.search(str(row.get("sim") or (posted or {}).get(k, {}).get("youtube_sim") or ""))
    model = row.get("model") if sim else None
    return f, lang, home, away, real, {
        "lang": L, "home": home, "away": away, "comp": COMP_NAME.get(f["comp"], ""),
        "sim": [int(sim.group(1)), int(sim.group(2))] if sim else ["?", "?"], "real": real, "verdict": model,
        "right": row.get("right") or [], "guesses": row.get("guesses", 0), "record": record_line(lang, done, k),
        "handle": cfg.get("handle", ""), "seed": zlib.crc32(k.encode())}


def caption(f, lang, home, away, real, o, link):
    L = TXT.get(lang, TXT["en"])
    h, a = home["name"], away["name"]
    m = f"{h} {real[0]}-{real[1]} {a}"
    title = next((t for t in (L["yt_title"].format(m=m) + " ⚽", L["yt_title"].format(m=m)) if len(t) <= 70), L["yt_title"].format(m=m))
    sim = "-".join(map(str, o["sim"]))
    W = winners.TXT.get(lang, winners.TXT["en"])  # the same sentences as the reply under the prediction video
    lines = [f"{h} vs {a} | {o['comp']}", W["real"].format(m=m)]
    if o["verdict"]:
        lines.append(W[o["verdict"]].format(s=sim))
    if o["right"]:
        lines.append(W["right"].format(w=", ".join(o["right"][:10])))
    elif o["guesses"]:
        lines.append(W["nobody"])
    if o["record"]:
        lines.append(o["record"] + ".")
    if link:
        lines.append(L["pred_link"].format(l=link))
    ctags = ["#" + t for t in COMP_TAGS.get(f["comp"], [])]
    tags = [tag(h), tag(a)] + ctags + ["#" + t for t in L["tags"] + GENERIC_TAGS.get(lang, [])]
    desc = "\n".join(lines + ["", L["subscribe"], "", L["disc"], "", " ".join(tags + ["#shorts"])])
    return {"title": title[:100], "description": desc[:4900], "comment": L["comment"],
            "playlists": [L["playlist"]],
            "tags": [h, a, o["comp"]] + COMP_TAGS.get(f["comp"], []) + L["tags"] + GENERIC_TAGS.get(lang, []) + ["shorts"]}


def render(name, o, out):
    video = out / f"{name}.mp4"
    meta = out / f"{name}.setup.json"
    meta.write_text(json.dumps(o, ensure_ascii=False), encoding="utf8")
    r = subprocess.run(["node", str(ROOT / "render.js"), "--page", "sim/result.html", "--home", o["home"]["name"], "--away", o["away"]["name"],
                        "--dur", "10.5", "--out", str(video), "--meta", str(meta)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"render failed: {r.stderr[-800:]}")
    return video


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--match", help="comma-separated text matched against match ids (only these)")
    ap.add_argument("--limit", type=int, help="max follow-ups this run")
    a = ap.parse_args()
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf8"))
    fc = cfg.get("followup", {})
    if not fc.get("youtube") and not a.dry_run:
        print("followup: off in config.json")
        return 0
    tz = ZoneInfo(cfg.get("timezone", "UTC"))
    now = dt.datetime.now(tz)
    today = now.date()
    done = json.loads(DONE.read_text()) if DONE.exists() else {}
    posted = json.loads(POSTED.read_text()) if POSTED.exists() else {}
    made = sum(1 for d in done.values() if str(d.get("followup_at", "")).startswith(today.isoformat()))
    n = max(0, fc.get("per_day", 2) - made)  # a dry run previews regardless of today's count
    n = a.limit if a.dry_run and a.limit is not None else min(n, a.limit) if a.limit is not None else n
    print(f"followup: {made} posted today, daily target {fc.get('per_day', 2)}")
    since = (today - dt.timedelta(days=fc.get("days", 3))).isoformat()
    picked = lambda k: not a.match or any(m.strip().lower() in k.lower() for m in a.match.split(","))
    todo = [(k, d) for k, d in done.items() if picked(k) and d.get("result") and not d.get("followup")
            and (a.match or d.get("date", "") >= since)
            # rows from before this feature have no guesser names: only a dry run (a preview) takes them
            and ("right" in d or a.dry_run)]
    # strongest match first, then the most recent
    todo.sort(key=lambda kd: (-interest.score(fixture(*kd), cfg), [-ord(c) for c in kd[1].get("date", "")]))
    todo = todo[:n]
    if not todo:
        print("followup: nothing to post")
        return 0
    out = ROOT / "out" / "followup" / today.isoformat()
    out.mkdir(parents=True, exist_ok=True)
    rc = 0
    for k, row in todo:
        f, lang, home, away, real, o = setup(k, row, done, cfg, posted)
        link = str(posted.get(k, {}).get("youtube", "")) if "/shorts/" in str(posted.get(k, {}).get("youtube", "")) else ""
        cap = caption(f, lang, home, away, real, o, link)
        name = "-".join(x for x in (f["comp"].lower(), f["h"].split("|")[0], f["a"].split("|")[0]) if x).replace(" ", "-")
        print(f"\n=== follow-up {home['name']} {real[0]}-{real[1]} {away['name']} (model {'-'.join(map(str, o['sim']))}, {o['verdict'] or '?'}) ===", flush=True)
        try:
            video = render(name, o, out)
        except Exception as e:
            print(f"  render FAILED: {e}")
            rc = 1
            continue
        (out / f"{name}.captions.json").write_text(json.dumps(cap, ensure_ascii=False, indent=1), encoding="utf8")
        if a.dry_run:
            print(f"  dry run: {video}\n  {cap['title']}\n  " + cap["description"].replace("\n", "\n  "))
            continue
        try:
            url = youtube.post(str(video), cap)
        except Exception as e:
            if any(x in str(e) for x in ("uploadLimitExceeded", "quotaExceeded")):
                print("  youtube: daily limit reached, follow-ups wait for tomorrow")
                break
            print(f"  youtube: FAILED {e}")
            rc = 1
            break
        print(f"  youtube: {url}", flush=True)
        done[k]["followup"] = url
        done[k]["followup_at"] = dt.datetime.now(tz).isoformat(timespec="minutes")
        DONE.write_text(json.dumps(done, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf8")
    return rc


if __name__ == "__main__":
    sys.exit(main())
