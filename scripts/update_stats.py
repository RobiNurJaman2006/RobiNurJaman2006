"""Regenerate the live SVGs (stats, streak heatmap, project cards). Stdlib only.

Runs daily in GitHub Actions; also works locally:  python scripts/update_stats.py
"""
import datetime as dt
import json
import math
import os
import re
import sys
import textwrap
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from theme import *  # noqa: F401,F403

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
TOKEN = os.environ.get("GITHUB_TOKEN")

LANG_COLORS = {
    "HTML": "#e34f26", "SCSS": "#cc6699", "CSS": "#563d7c", "JavaScript": "#f7df1e",
    "Python": "#3776ab", "C++": "#00599c", "PHP": "#777bb4", "Java": "#b07219",
    "TypeScript": "#3178c6", "Kotlin": "#a97bff", "Dart": "#00b4ab", "Blade": "#f7523f",
}


def get(url, api=True):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-bot"})
    if api:
        req.add_header("Accept", "application/vnd.github+json")
        if TOKEN:
            req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read().decode("utf-8")
    return json.loads(data) if api else data


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name)


def fmt(n):
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


# --------------------------------------------------------------------------- data
def contributions():
    html = get(f"https://github.com/users/{USER}/contributions", api=False)
    days = {}
    for date, cid, lvl in re.findall(r'data-date="([\d-]+)" id="([^"]+)" data-level="(\d)"', html):
        days[cid] = [date, int(lvl), 0]
    for cid, txt in re.findall(r'for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        if cid in days:
            m = re.match(r"\s*([\d,]+) contribution", txt)
            days[cid][2] = int(m.group(1).replace(",", "")) if m else 0
    out = sorted((dt.date.fromisoformat(d), lvl, n) for d, lvl, n in days.values())
    return out


def streaks(days):
    counts = [n for _, _, n in days]
    longest = run = 0
    for n in counts:
        run = run + 1 if n else 0
        longest = max(longest, run)
    cur = 0
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today not yet committed: don't break the streak
        i -= 1
    while i >= 0 and counts[i]:
        cur += 1
        i -= 1
    return cur, longest


# --------------------------------------------------------------------------- stats card
def stats_card(user, repos, total):
    W, H = 920, 260
    stars = sum(r["stargazers_count"] for r in repos)
    metrics = [("contribs", total), ("repos", user["public_repos"]), ("followers", user["followers"]),
               ("following", user["following"]), ("stars", stars)]
    langs = {}
    for r in repos:
        if r["language"]:
            langs[r["language"]] = langs.get(r["language"], 0) + max(r["size"], 1)
    tot = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]

    css = BASE_CSS + """
.bar{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow 1.2s cubic-bezier(.2,.9,.3,1) forwards}
@keyframes grow{to{transform:scaleY(1)}}
.sq{opacity:0;animation:fade .25s forwards}
.shine{animation:shine 3s ease-in-out infinite}
@keyframes shine{0%,100%{opacity:.85}50%{opacity:1}}
"""
    out = [svg_open(W, H, css, "GitHub stats"), f'<rect class="frame" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/>']
    out.append(section_header(26, 36, "stats", "gh api /users/" + USER))
    # bars
    base, maxh = 210, 130
    mx = max(math.log10(v + 1) for _, v in metrics) or 1
    for i, (lbl, v) in enumerate(metrics):
        x = 40 + i * 92
        h = max(6, maxh * math.log10(v + 1) / mx)
        d = 0.2 + i * 0.15
        # bar built from stacked pixel blocks for the "contribution squares" look
        out.append(f'<g class="bar" style="animation-delay:{d:.2f}s">')
        y = base
        k = 0
        while y > base - h:
            bh = min(9, y - (base - h))
            op = 0.35 + 0.65 * (k % 4 == 0 or y - bh <= base - h)
            out.append(f'<rect x="{x}" y="{y - bh:.1f}" width="44" height="{bh - 2:.1f}" fill="{RED if i == 0 else GREEN}" opacity="{op:.2f}"/>')
            y -= bh + 0
            k += 1
        out.append("</g>")
        out.append(f'<text x="{x + 22}" y="{base - h - 10:.0f}" text-anchor="middle" class="h fade" style="animation-delay:{d + 1:.2f}s">{fmt(v)}</text>')
        out.append(f'<text x="{x + 22}" y="{base + 22}" text-anchor="middle" class="m" font-size="11">{lbl}</text>')
    # languages grid
    out.append(section_header(520, 36, "languages", "by repo size"))
    gx, gy, cs = 520, 60, 16
    cells = []
    for lang, v in top:
        cells += [lang] * round(60 * v / tot)
    cells = (cells + [None] * 60)[:60]
    for i, lang in enumerate(cells):
        cx, cy = gx + (i % 12) * (cs + 3), gy + (i // 12) * (cs + 3)
        fill = LANG_COLORS.get(lang, GREEN_DIM) if lang else LEVELS[0]
        out.append(f'<rect class="sq" x="{cx}" y="{cy}" width="{cs}" height="{cs}" rx="2" fill="{fill}" style="animation-delay:{0.4 + i * 0.025:.2f}s"/>')
    for i, (lang, v) in enumerate(top):
        ly = 72 + i * 22
        out.append(f'<g class="fade" style="animation-delay:{1.2 + i * 0.12:.2f}s"><rect x="770" y="{ly - 9}" width="10" height="10" fill="{LANG_COLORS.get(lang, GREEN_DIM)}"/>'
                   f'<text x="788" y="{ly}" class="t" font-size="12">{esc(lang)}</text>'
                   f'<text x="{W - 26}" y="{ly}" text-anchor="end" class="m" font-size="12">{100 * v / tot:.0f}%</text></g>')
    out.append(f'<text x="{W - 26}" y="{H - 16}" text-anchor="end" class="m" font-size="10">updated {dt.date.today().isoformat()}</text>')
    out.append("</svg>")
    write("stats.svg", "\n".join(out))


# --------------------------------------------------------------------------- streak heatmap
def streak_card(days):
    W, H = 920, 230
    cur, longest = streaks(days)
    total = sum(n for _, _, n in days)
    css = BASE_CSS + f"""
.d{{opacity:0;animation:fade .3s forwards}}
.sweep{{animation:sweep 5s linear 2.5s infinite}}
@keyframes sweep{{from{{transform:translateX(-60px)}}to{{transform:translateX(760px)}}}}
.hot{{animation:hot 1.8s ease-in-out infinite}}
@keyframes hot{{50%{{fill:#b8ffdf}}}}
"""
    out = [svg_open(W, H, css, "contribution streak"), f'<rect class="frame" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/>']
    out.append(section_header(26, 36, "streak", "git log --since='1 year ago' | wc -l"))
    gx, gy, cs, g = 26, 70, 11, 2.6
    first = days[0][0] if days else dt.date.today()
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    months = {}
    out.append('<defs><linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
               '<stop offset=".5" stop-color="#fff" stop-opacity=".18"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
               f'<clipPath id="hm"><rect x="{gx}" y="{gy}" width="{53 * (cs + g)}" height="{7 * (cs + g)}"/></clipPath></defs>')
    last = days[-1][0] if days else None
    for d, lvl, n in days:
        idx = (d - start).days
        wk, wd = idx // 7, idx % 7
        x, y = gx + wk * (cs + g), gy + wd * (cs + g)
        months.setdefault((d.year, d.month), x)
        cls = "d hot" if (d == last and n) else "d"
        out.append(f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{cs}" height="{cs}" rx="2" fill="{LEVELS[lvl]}" style="animation-delay:{(wk + wd) * 0.02:.2f}s"/>')
    for (yr, mo), x in list(months.items())[1:]:
        out.append(f'<text x="{x:.0f}" y="{gy - 8}" class="m" font-size="10">{dt.date(yr, mo, 1):%b}</text>')
    out.append(f'<rect class="sweep" x="{gx}" y="{gy}" width="60" height="{7 * (cs + g)}" fill="url(#sw)" clip-path="url(#hm)"/>')
    # numbers
    nx = gx + 53 * (cs + g) + 18
    for i, (lbl, v, col) in enumerate([("total / yr", total, GREEN), ("current", f"{cur} days", RED), ("longest", f"{longest} days", TEXT)]):
        y = gy + 12 + i * 34
        out.append(f'<g class="fade" style="animation-delay:{1.4 + i * 0.2:.1f}s"><text x="{nx}" y="{y}" font-size="18" font-weight="700" fill="{col}">{fmt(v) if isinstance(v, int) else v}</text>'
                   f'<text x="{nx}" y="{y + 14}" class="m" font-size="10">{lbl}</text></g>')
    # legend
    ly = gy + 7 * (cs + g) + 26
    out.append(f'<text x="{gx}" y="{ly + 9}" class="m" font-size="10">less</text>')
    for i, c in enumerate(LEVELS):
        out.append(f'<rect x="{gx + 32 + i * 15}" y="{ly}" width="{cs}" height="{cs}" rx="2" fill="{c}"/>')
    out.append(f'<text x="{gx + 32 + 5 * 15 + 4}" y="{ly + 9}" class="m" font-size="10">more</text>')
    out.append(f'<text x="{W - 26}" y="{ly + 9}" text-anchor="end" class="m" font-size="10">updated {dt.date.today().isoformat()}</text>')
    out.append("</svg>")
    write("streak.svg", "\n".join(out))


# --------------------------------------------------------------------------- project cards
def project_cards(repos, n=4):
    picks = [r for r in repos if not r["fork"] and r["name"] != USER]
    picks.sort(key=lambda r: (r["stargazers_count"], r["pushed_at"]), reverse=True)
    picks = picks[:n]
    names = []
    for i, r in enumerate(picks):
        W, H = 450, 150
        lang = r["language"] or "Code"
        col = LANG_COLORS.get(lang, GREEN_DIM)
        desc = r["description"] or "no description yet — open the repo to see what's inside."
        lines = textwrap.wrap(desc, 52)[:2]
        css = BASE_CSS + f".card{{animation:glow 3s ease-in-out {i * 0.6:.1f}s infinite}}@keyframes glow{{50%{{stroke:{GREEN_DIM}}}}}"
        out = [svg_open(W, H, css, r["name"]),
               f'<rect class="frame card" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10"/>',
               f'<rect x="20" y="25" width="10" height="10" class="r"/>',
               f'<text x="38" y="35" class="h" font-size="14">{esc(r["name"][:34])}</text>',
               f'<rect x="{W - 76}" y="20" width="56" height="20" rx="10" fill="none" stroke="{BORDER}"/>',
               f'<text x="{W - 48}" y="34" text-anchor="middle" class="m" font-size="10">public</text>']
        for k, ln in enumerate(lines):
            out.append(f'<text x="20" y="{70 + k * 18}" class="t" font-size="12">{esc(ln)}</text>')
        pushed = r["pushed_at"][:10]
        out += [f'<circle cx="26" cy="124" r="5" fill="{col}"/>',
                f'<text x="38" y="128" class="t" font-size="11">{esc(lang)}</text>',
                f'<text x="140" y="128" class="m" font-size="11">★ {r["stargazers_count"]}</text>',
                f'<text x="{W - 20}" y="128" text-anchor="end" class="m" font-size="11">pushed {pushed}</text>',
                "</svg>"]
        write(f"project-{i}.svg", "\n".join(out))
        names.append((r["name"], r["html_url"]))
    return names


def update_readme(projects):
    path = os.path.join(ROOT, "README.md")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        md = f.read()
    stamp = dt.date.today().strftime("%Y%m%d")
    cells = "\n".join(
        f'<a href="{url}"><img src="assets/project-{i}.svg?v={stamp}" width="49%" alt="{esc(name)}"/></a>'
        for i, (name, url) in enumerate(projects)
    )
    md = re.sub(r"(<!-- PROJECTS:START -->).*?(<!-- PROJECTS:END -->)", lambda m: f"{m.group(1)}\n{cells}\n{m.group(2)}", md, flags=re.S)
    # bust browser/CDN caches for the daily-updated images
    md = re.sub(r'(src="assets/(?:stats|streak)\.svg)(\?v=[^"]*)?"', rf'\1?v={stamp}"', md)
    with open(path, "w", encoding="utf-8") as f:
        f.write(md)
    print("README projects updated")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    user = get(f"https://api.github.com/users/{USER}")
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    days = contributions()
    total = sum(n for _, _, n in days)
    stats_card(user, repos, total)
    streak_card(days)
    update_readme(project_cards(repos))
