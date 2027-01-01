"""How much a match is worth a YouTube Short: big clubs, derbies and national teams first, quiet leagues last.

The YouTube slot posts only matches at or above `youtube_selection.min_score` (config.json), best first, a few a day:
a handful of strong videos does better on Shorts than many ordinary ones.
"""
import json, pathlib

VIEWS = pathlib.Path(__file__).resolve().parent.parent / "data/team_views.json"

# competition base weight (national teams count via UNL)
COMP = {"UCL": 2, "UNL": 1, "EN1": 1, "ES1": 1, "TR1": 1, "IT1": 1, "DE1": 1, "UEL": 1,
        "FR1": 0.5, "UECL": 0, "UWCL": -3}

# clubs and national teams people search for; same keys as leagues.py / teams.py
BIG = {
    "real madrid|ESP", "barcelona|ESP", "atletico madrid|ESP",
    "manchester city|ENG", "manchester united|ENG", "liverpool|ENG", "arsenal|ENG", "chelsea|ENG", "tottenham hotspur|ENG",
    "bayern munchen|GER", "borussia dortmund|GER",
    "juventus|ITA", "inter|ITA", "ac milan|ITA", "napoli|ITA",
    "paris saint-germain|FRA",
    "galatasaray|TUR", "fenerbahce|TUR", "besiktas|TUR",
    "spain|NAT", "france|NAT", "england|NAT", "germany|NAT", "italy|NAT", "portugal|NAT", "netherlands|NAT", "belgium|NAT",
}
MID = {
    "trabzonspor|TUR", "benfica|POR", "porto|POR", "sporting cp|POR", "ajax|NED", "psv eindhoven|NED", "feyenoord|NED",
    "as roma|ITA", "lazio roma|ITA", "atalanta|ITA", "bayer leverkusen|GER", "rb leipzig|GER", "schalke 04|GER",
    "newcastle united|ENG", "aston villa|ENG", "olympique marseille|FRA", "olympique lyonnais|FRA", "monaco|FRA",
    "sevilla|ESP", "real betis|ESP", "athletic|ESP", "celtic|SCO", "rangers|SCO",
    "croatia|NAT", "switzerland|NAT", "denmark|NAT", "austria|NAT", "poland|NAT", "serbia|NAT", "scotland|NAT",
}
DERBIES = {frozenset(p) for p in [
    ("galatasaray|TUR", "fenerbahce|TUR"), ("galatasaray|TUR", "besiktas|TUR"), ("fenerbahce|TUR", "besiktas|TUR"),
    ("trabzonspor|TUR", "fenerbahce|TUR"), ("trabzonspor|TUR", "galatasaray|TUR"), ("trabzonspor|TUR", "besiktas|TUR"),
    ("real madrid|ESP", "barcelona|ESP"), ("real madrid|ESP", "atletico madrid|ESP"), ("sevilla|ESP", "real betis|ESP"),
    ("barcelona|ESP", "atletico madrid|ESP"),
    ("manchester united|ENG", "manchester city|ENG"), ("liverpool|ENG", "manchester united|ENG"), ("liverpool|ENG", "everton|ENG"),
    ("arsenal|ENG", "tottenham hotspur|ENG"), ("chelsea|ENG", "arsenal|ENG"), ("chelsea|ENG", "tottenham hotspur|ENG"),
    ("liverpool|ENG", "manchester city|ENG"), ("arsenal|ENG", "manchester city|ENG"), ("arsenal|ENG", "liverpool|ENG"),
    ("ac milan|ITA", "inter|ITA"), ("as roma|ITA", "lazio roma|ITA"), ("juventus|ITA", "inter|ITA"), ("juventus|ITA", "torino|ITA"),
    ("bayern munchen|GER", "borussia dortmund|GER"), ("borussia dortmund|GER", "schalke 04|GER"),
    ("paris saint-germain|FRA", "olympique marseille|FRA"), ("olympique lyonnais|FRA", "olympique marseille|FRA"),
    ("benfica|POR", "porto|POR"), ("benfica|POR", "sporting cp|POR"), ("ajax|NED", "feyenoord|NED"), ("celtic|SCO", "rangers|SCO"),
    ("england|NAT", "germany|NAT"), ("spain|NAT", "portugal|NAT"), ("france|NAT", "germany|NAT"), ("italy|NAT", "germany|NAT"),
]}


def team(k, priority):
    if k in priority:
        # the channel's own audience (Turkish big clubs, the national team). A priority club that is not a big
        # club (Trabzonspor) only gets a small lift: its matches against small sides drew almost no views
        # (Trabzonspor vs Eyupspor: 4 views in 10 h, while Kocaelispor vs Fenerbahce passed 1.3K).
        # 5 (was 4): Galatasaray/Fenerbahce videos grow the channel most (YouTube analytics 2026-12-06),
        # so a Turkish big club against a small side now ranks with a big European fixture
        return 5 if k in BIG or k.endswith("|NAT") else 2
    return 3 if k in BIG else 1 if k in MID else 0


_views = None


def views_bonus(f, cfg):
    """Teams whose past YouTube videos drew the most views (data/team_views.json, written weekly by autopost/views.py)
    lift their new matches: the two teams' bonuses added, at most config views.max_bonus."""
    global _views
    if _views is None:
        try:
            _views = json.loads(VIEWS.read_text(encoding="utf8")).get("teams", {})
        except (OSError, ValueError):
            _views = {}
    b = sum(_views.get(k, {}).get("bonus", 0) for k in (f["h"], f["a"]))
    return min(b, (cfg.get("views") or {}).get("max_bonus", 3))


def score(f, cfg):
    pr = set(cfg.get("priority_teams", []))
    s = COMP.get(f["comp"], 0) + team(f["h"], pr) + team(f["a"], pr)
    if frozenset((f["h"], f["a"])) in DERBIES:
        s += 4
    return s + views_bonus(f, cfg)


def why(f, cfg):
    """short label for the run log"""
    b = views_bonus(f, cfg)
    return (f"interest {score(f, cfg):g}" + (" derby" if frozenset((f["h"], f["a"])) in DERBIES else "")
            + (f" views+{b}" if b else ""))
