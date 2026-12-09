"""Draws an isometric 'contribution city' SVG: one building per day of the last year.

On GitHub Actions it reads your real contribution calendar (needs GITHUB_TOKEN and
USERNAME in the environment). With --demo it makes up a year so you can preview it.

    python scripts/city.py                 -> assets/city.svg from your real data
    python scripts/city.py --demo out.svg  -> preview with fake data
"""
import json, math, os, random, sys, urllib.request
from datetime import date, timedelta

# ---- palette (Cinnamoroll-ish night) ----
BG, GRID = "#0d1117", "#161b22"
TEXT, MUTED = "#e6edf3", "#7d8590"
BLUE, PINK, BROWN = "#5ABDFF", "#FF8888", "#CC9871"
FONT = "'JetBrains Mono', 'Fira Code', Consolas, 'Courier New', monospace"
# per level: (top, left face, right face)
LEVELS = [
    ("#1b2230", "#151b26", "#11161f"),   # quiet (flat tile)
    ("#2b4a7a", "#1d3254", "#172843"),
    ("#3e7fd0", "#28568f", "#1f4370"),
    ("#5ABDFF", "#3a86bd", "#2d6a96"),
    ("#A8DEFF", "#5ABDFF", "#3f95cf"),   # skyscraper
]
WINDOW_ON, WINDOW_OFF = "#FFE9A8", "#0f1522"


def fetch_real(user, token):
    q = {"query": 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{'
                  'weeks{contributionDays{date contributionCount}}}}}}', "variables": {"u": user}}
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps(q).encode(),
                                 {"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in weeks]


def fake_year():
    rnd = random.Random(7)
    start = date.today() - timedelta(days=date.today().weekday() + 1 + 52 * 7)
    weeks, day, burst = [], start, 0
    for _ in range(53):
        week = []
        for _ in range(7):
            if day > date.today():
                break
            burst = min(6, max(0, burst + rnd.choice([-1, -1, 0, 1, 1])))
            n = 0 if rnd.random() < 0.5 else int(rnd.expovariate(0.4) + burst)
            week.append((day.isoformat(), n))
            day += timedelta(days=1)
        weeks.append(week)
    return weeks


def poly(pts, fill, extra=""):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}"{extra}/>'


def render(weeks):
    days = [d for w in weeks for d in w]
    counts = sorted(c for _, c in days if c > 0) or [1]
    q = lambda p: counts[min(len(counts) - 1, int(len(counts) * p))]
    cuts = [q(.25), q(.5), q(.75)]
    level = lambda c: 0 if c == 0 else 1 + sum(c > k for k in cuts)
    peak = max(c for _, c in days) or 1
    total = sum(c for _, c in days)
    active = sum(1 for _, c in days if c)
    best_date, best = max(days, key=lambda d: d[1])

    streak = 0
    for _, c in reversed(days):
        if c == 0 and streak == 0 and _ == days[-1][0]:
            continue  # today isn't over yet
        if c == 0:
            break
        streak += 1

    W, H, T = 1560, 1180, 22
    ox, oy = 60, 470
    u = (T, T / 2)      # one week along -> down-right
    v = (T, -T / 2)     # one weekday along -> up-right
    out = []

    # backdrop: faint grid, stars, moon, clouds
    out.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    for gx in range(0, W, 60):
        out.append(f'<line x1="{gx}" y1="0" x2="{gx}" y2="{H}" stroke="{GRID}" stroke-width="1"/>')
    for gy in range(0, H, 60):
        out.append(f'<line x1="0" y1="{gy}" x2="{W}" y2="{gy}" stroke="{GRID}" stroke-width="1"/>')
    rnd = random.Random(3)
    for i in range(55):
        sx, sy = rnd.uniform(760, 1500), rnd.uniform(190, 420)
        r = rnd.choice([1, 1, 1.4, 2])
        out.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{r}" fill="#cfe9ff" class="tw" '
                   f'style="animation-delay:{rnd.uniform(0, 4):.1f}s"/>')
    out.append(f'<circle cx="1440" cy="290" r="70" fill="url(#glow)"/>'
               f'<circle cx="1440" cy="290" r="30" fill="#FFF6E5"/><circle cx="1455" cy="280" r="26" fill="{BG}"/>')
    cloud = ('<path d="M0 0 a22 22 0 0 1 36 -15 a28 28 0 0 1 52 7 a18 18 0 0 1 4 36 h-88 '
             'a14 14 0 0 1 -4 -28 z" fill="#ffffff" opacity="0.10"/>')
    out.append(f'<g transform="translate(980 260)"><g class="drift">{cloud}</g></g>')
    out.append(f'<g transform="translate(1180 420) scale(.7)"><g class="drift2">{cloud}</g></g>')

    # header
    out.append(f'<text x="36" y="76" font-size="38" font-weight="700" fill="{TEXT}">'
               f'<tspan fill="{BLUE}">~/</tspan>contribution-city</text>')
    out.append(f'<text x="{W-36}" y="76" text-anchor="end" font-size="22" fill="{MUTED}">// ☁</text>')
    out.append(f'<line x1="36" y1="100" x2="{W-36}" y2="100" stroke="#1f3a52" stroke-width="2"/>')
    out.append(f'<line x1="36" y1="100" x2="266" y2="100" stroke="{BLUE}" stroke-width="4"/>')
    out.append(f'<text x="36" y="174" font-size="28" fill="{TEXT}"><tspan fill="{PINK}">$</tspan> '
               f'render-city --last 365d <tspan fill="{MUTED}"># one building per day</tspan></text>')

    # stats
    def fmt(d):
        return date.fromisoformat(d).strftime("%b %-d")
    stats = [
        f'<tspan fill="{BLUE}" font-weight="700">{total:,}</tspan> contributions · last 365 days',
        f'busiest day <tspan fill="{TEXT}">{fmt(best_date)}</tspan> · {best}',
        f'{active} active days · streak <tspan fill="{PINK}">{streak}</tspan>',
    ]
    for i, s in enumerate(stats):
        out.append(f'<text x="{W-36}" y="{478 + i*39}" text-anchor="end" font-size="24" fill="{MUTED}">{s}</text>')

    # city: draw back to front
    cells = [(wi, di, c, d) for wi, w in enumerate(weeks) for di, (d, c) in enumerate(w)]
    if weeks and len(weeks[0]) < 7:  # first week may start mid-week
        off = 7 - len(weeks[0])
        cells = [(wi, di + (off if wi == 0 else 0), c, d) for wi, di, c, d in cells]
    cells.sort(key=lambda t: (t[0] - t[1], t[0]))
    pad = 2.5
    for wi, di, c, d in cells:
        bx = ox + wi * u[0] + di * v[0]
        by = oy + wi * u[1] + di * v[1]
        lv = level(c)
        top, left, right = LEVELS[lv]
        # footprint corners (inset a little so buildings have gaps)
        A = (bx + pad * 2, by)
        B = (bx + T, by + T / 2 - pad)
        C = (bx + 2 * T - pad * 2, by)
        D = (bx + T, by - T / 2 + pad)
        if lv == 0:
            out.append(poly([(bx, by), (bx + T, by + T / 2), (bx + 2 * T, by), (bx + T, by - T / 2)], top,
                            f' stroke="{BG}" stroke-width="1"'))
            continue
        h = 10 + math.sqrt(c / peak) * 200
        up = lambda p: (p[0], p[1] - h)
        is_best = (d == best_date)
        if is_best:
            top, left, right = "#FFC4C4", PINK, "#d96c6c"
        out.append(poly([A, B, up(B), up(A)], left))
        out.append(poly([B, C, up(C), up(B)], right))
        out.append(poly([up(A), up(B), up(C), up(D)], top))
        # windows on both visible faces
        floors = int(h // 13)
        wr = random.Random(hash(d))
        for f in range(floors):
            yy = 8 + f * 13
            for face, (P, Q) in (("l", (A, B)), ("r", (B, C))):
                for s in (0.3, 0.65):
                    lit = wr.random() < 0.55
                    x0 = P[0] + (Q[0] - P[0]) * s
                    y0 = P[1] + (Q[1] - P[1]) * s - yy
                    dx, dy = (Q[0] - P[0]) * 0.16, (Q[1] - P[1]) * 0.16
                    out.append(poly([(x0, y0), (x0 + dx, y0 + dy), (x0 + dx, y0 + dy - 5), (x0, y0 - 5)],
                                    WINDOW_ON if lit else WINDOW_OFF,
                                    ' class="win"' if lit and wr.random() < 0.15 else ""))

    # legend
    ly = H - 82
    out.append(f'<text x="36" y="{ly+16}" font-size="22" fill="{MUTED}">quiet</text>')
    for i, (t, _, _) in enumerate(LEVELS):
        out.append(f'<rect x="{136 + i*31}" y="{ly-4}" width="22" height="22" fill="{t}"/>')
    out.append(f'<rect x="{136 + 5*31}" y="{ly-4}" width="22" height="22" fill="{PINK}"/>')
    out.append(f'<text x="{136 + 6*31 + 6}" y="{ly+16}" font-size="22" fill="{MUTED}">skyscraper · best day</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution city: {total} contributions in the last year, busiest day {best_date} with {best}">
<defs><radialGradient id="glow"><stop offset="0" stop-color="#FFF6E5" stop-opacity=".25"/><stop offset="1" stop-color="#FFF6E5" stop-opacity="0"/></radialGradient></defs>
<style>
  text {{ font-family: {FONT}; }}
  .tw {{ animation: tw 3.5s ease-in-out infinite; }}
  .win {{ animation: tw 5s ease-in-out infinite; }}
  .drift {{ animation: drift 14s ease-in-out infinite alternate; }}
  .drift2 {{ animation: drift 18s ease-in-out infinite alternate-reverse; }}
  @keyframes tw {{ 50% {{ opacity: .25; }} }}
  @keyframes drift {{ to {{ transform: translateX(40px); }} }}
</style>
{chr(10).join(out)}
</svg>
'''


if __name__ == "__main__":
    if "--demo" in sys.argv:
        weeks, path = fake_year(), sys.argv[-1]
    else:
        weeks = fetch_real(os.environ["USERNAME"], os.environ["GITHUB_TOKEN"])
        path = "assets/city.svg"
    open(path, "w").write(render(weeks))
    print("wrote", path)
