#!/usr/bin/env python3
"""Draws the two animated SVGs on my profile. Stdlib only.

  GH_TOKEN=... python3 render.py out    fetch live data, write out/*.svg
  python3 render.py --check             self-check on made-up data, no network
"""
import json
import os
import pathlib
import re
import sys
import urllib.request
import xml.dom.minidom
from datetime import date
from html import escape

LOGIN = "Harsh-BH"
W = 840
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]

THEMES = {
    "dark": dict(bg="#1a1b26", bar="#16161e", line="#2f3549", fg="#c0caf5", dim="#7982a9",
                 blue="#7aa2f7", cyan="#7dcfff", green="#9ece6a", purple="#bb9af7",
                 red="#f7768e", amber="#e0af68",
                 cells=["#282c40", "#3a5f45", "#548050", "#79ab59", "#9ece6a"]),
    "light": dict(bg="#f6f7fb", bar="#e9ebf3", line="#d0d4e2", fg="#343b58", dim="#646b8c",
                  blue="#2e5fc9", cyan="#00708f", green="#44692a", purple="#7a45c8",
                  red="#c8324f", amber="#94610a",
                  cells=["#dde0eb", "#c0dfad", "#90c477", "#5d9a46", "#39702a"]),
}

ARCH = r"""
                   -`
                  .o+`
                 `ooo/
                `+oooo:
               `+oooooo:
               -+oooooo+:
             `/:-:++oooo+:
            `/++++/+++++++:
           `/++++++++++++++:
          `/+++ooooooooooooo/`
         ./ooosssso++osssssso+`
        .oossssso-````/ossssss+`
       -osssssso.      :ssssssso.
      :osssssss/        osssso+++.
     /ossssssss/        +ssssooo/-
   `/ossssso+/:-        -:/+osssso+-
  `+sso+:-`                 `.-/+oso:
 `++:.                           `-/+/
 .`                                 `/
""".strip("\n").split("\n")


def fetch():
    query = """query($login:String!){user(login:$login){createdAt
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
      contributionsCollection{contributionCalendar{totalContributions
        weeks{contributionDays{weekday contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "User-Agent": LOGIN})
    body = json.load(urllib.request.urlopen(req, timeout=30))
    if body.get("errors"):
        sys.exit(f"GitHub API: {body['errors']}")
    user = body["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    return dict(
        since=date.fromisoformat(user["createdAt"][:10]),
        repos=user["repositories"]["totalCount"],
        total=cal["totalContributions"],
        # (week, weekday, level 0-4), oldest first
        days=[(w, d["weekday"], LEVELS.index(d["contributionLevel"]))
              for w, week in enumerate(cal["weeks"]) for d in week["contributionDays"]])


def age(since, today):
    months = (today.year - since.year) * 12 + today.month - since.month - (today.day < since.day)
    years, months = divmod(months, 12)
    parts = [f"{n} {unit}{'s' * (n != 1)}" for n, unit in ((years, "year"), (months, "month")) if n]
    return ", ".join(parts) or "under a month"


def frame(t, h, title, label, css, body):
    """A terminal window. Everything is visible without animation; motion is only added on top."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{escape(label)}">
<style>
text{{font:13px {FONT};fill:{t['fg']};white-space:pre}}
.dim{{fill:{t['dim']}}}.k{{fill:{t['blue']};font-weight:600}}.g{{fill:{t['green']}}}.c{{fill:{t['cyan']}}}.p{{fill:{t['purple']}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="10" fill="{t['bg']}" stroke="{t['line']}"/>
<path d="M1 32V10.5A9.5 9.5 0 0 1 10.5 1H{W - 10.5}A9.5 9.5 0 0 1 {W - 1} 10.5V32Z" fill="{t['bar']}"/>
<circle cx="20" cy="16.5" r="5.5" fill="{t['red']}"/><circle cx="38" cy="16.5" r="5.5" fill="{t['amber']}"/><circle cx="56" cy="16.5" r="5.5" fill="{t['green']}"/>
<text class="dim" x="{W / 2}" y="21" text-anchor="middle">{escape(title)}</text>
{body}
</svg>
"""


def hero(t, data, today):
    rows = [
        ("OS", "Arch Linux x86_64"),
        ("Host", "IIT Kharagpur, class of 2027"),
        ("Uptime", f"{age(data['since'], today)} on GitHub"),
        ("Setup", "zsh, Neovim, Hyprland"),
        None,
        ("Now", "Founding Software Engineer @ Corra Club"),
        ("Next", "Associate Software Engineer @ Capital One"),
        ("Prev", "AI Engineer Intern @ AWL, Sapporo"),
        None,
        ("Languages", "Go, C++, Python, TypeScript"),
        ("Into", "sandboxes, runtimes, LLM infrastructure"),
        ("Packages", f"{data['repos']} public repos"),
        ("Activity", f"{data['total']:,} contributions in the last year"),
    ]
    top, step, x = 88, 15, 342
    out = ['<text x="24" y="60"><tspan class="g">harsh@iitkgp</tspan> <tspan class="c">~</tspan> <tspan class="p">$</tspan> neofetch</text>']
    for i, line in enumerate(ARCH):
        out.append(f'<text class="logo c" style="animation-delay:{.25 + i * .04:.2f}s,{i * .16 - 6:.2f}s;font-size:12px" x="24" y="{top + i * step}">{escape(line)}</text>')
    out.append(f'<text class="in" style="animation-delay:.3s" x="{x}" y="{top}"><tspan class="g" font-weight="600">harsh</tspan>@<tspan class="g" font-weight="600">iitkgp</tspan></text>')
    out.append(f'<text class="in dim" style="animation-delay:.35s" x="{x}" y="{top + step}">------------</text>')
    for i, row in enumerate(rows):
        if row:
            out.append(f'<text class="in" style="animation-delay:{.45 + i * .09:.2f}s" x="{x}" y="{top + (i + 2) * step + 3}"><tspan class="k">{row[0]}</tspan>: {escape(row[1])}</text>')
    for i, colour in enumerate(("red", "amber", "green", "cyan", "blue", "purple")):
        out.append(f'<rect class="in" style="animation-delay:{1.7 + i * .05:.2f}s" x="{x + i * 28}" y="{top + 16 * step - 4}" width="28" height="14" fill="{t[colour]}"/>')
    y, code = top + 20 * step + 8, "./build.sh && ./measure.sh && git push"
    width = len(code) * 7.83
    out.append(f'<text x="24" y="{y}"><tspan class="g">harsh@iitkgp</tspan> <tspan class="c">~</tspan> <tspan class="p">$</tspan></text>')
    out.append(f'<text class="type" x="157" y="{y}" textLength="{width:.0f}">{escape(code)}</text>')
    out.append(f'<rect class="cur" x="{157 + width + 4:.0f}" y="{y - 11}" width="8" height="14" fill="{t["fg"]}"/>')
    css = f""".in{{animation:in .35s ease-out both}}
@keyframes in{{from{{opacity:0}}}}
.logo{{animation:in .35s ease-out both,hue 6s ease-in-out infinite}}
@keyframes hue{{0%,100%{{fill:{t['cyan']}}}33%{{fill:{t['blue']}}}66%{{fill:{t['purple']}}}}}
.type{{animation:type 1.6s steps({len(code)}) 2.2s both}}
@keyframes type{{from{{clip-path:inset(-4px 100% -4px 0)}}to{{clip-path:inset(-4px 0 -4px 0)}}}}
.cur{{animation:in .01s 3.8s both,blink 1.1s steps(1) 3.8s infinite}}
@keyframes blink{{50%{{opacity:0}}}}"""
    label = "Terminal running neofetch. " + ". ".join(f"{k}: {v}" for k, v in filter(None, rows))
    return frame(t, y + 22, "harsh@iitkgp: ~", label, css, "\n".join(out))


LOOP, WAVE = 16, 1.8  # seconds per cycle; how far the last column lags the first
PITCH, CELL, TOP = 14, 11, 84


def compact(days):
    """Pack live days to the start of the heap, column by column. Returns (day, new_week, new_weekday)."""
    live = [d for d in days if d[2]]
    return [(d, i // 7, i % 7) for i, d in enumerate(live)]


def heap(t, data):
    days = data["days"]
    weeks = days[-1][0] + 1
    left = (W - weeks * PITCH + PITCH - CELL) / 2
    moved, dead = compact(days), [d for d in days if not d[2]]

    def cell(day, cls, style=""):
        w, wd, level = day
        return (f'<rect class="{cls}" style="animation-delay:{w * WAVE / weeks:.2f}s{style}" x="{left + w * PITCH:g}" y="{TOP + wd * PITCH}" '
                f'width="{CELL}" height="{CELL}" rx="2" fill="{t["cells"][level]}"/>')

    out = ['<text x="24" y="60"><tspan class="g">harsh@iitkgp</tspan> <tspan class="c">~</tspan> <tspan class="p">$</tspan> ./gc --heap contributions --policy mark-compact</text>']
    out += [cell(d, "d") for d in dead]
    out += [cell(d, "l", f";--x:{(w - d[0]) * PITCH}px;--y:{(wd - d[1]) * PITCH}px") for d, w, wd in moved]
    y = TOP + 7 * PITCH + 22
    # (text, from %, to %) in step with the keyframes below
    phases = [("mark: tracing every day with a contribution", 4, 24),
              ("sweep: freeing the empty days", 25, 43),
              ("compact: sliding survivors together", 44, 64),
              (f"done: {len(moved)} live, {len(dead)} freed, 0 leaked", 65, 97)]
    css = f""".l,.d{{stroke-width:1.5;stroke-opacity:0;animation:{LOOP}s ease-in-out infinite}}
.l{{stroke:{t['amber']};animation-name:l}}.d{{stroke:{t['red']};animation-name:d}}
@keyframes l{{0%,4%{{stroke-opacity:0}}7%{{stroke-opacity:1}}13%{{stroke-opacity:0}}44%{{transform:none}}53%,86%{{transform:translate(var(--x),var(--y))}}95%,100%{{transform:none}}}}
@keyframes d{{0%,4%{{stroke-opacity:0;opacity:1}}7%,25%{{stroke-opacity:.9;opacity:1}}31%{{stroke-opacity:0;opacity:0}}88%{{stroke-opacity:0;opacity:0}}96%,100%{{stroke-opacity:0;opacity:1}}}}
"""
    for i, (text, a, b) in enumerate(phases):
        # Only the last line is visible when animation is off.
        hidden = "" if i == len(phases) - 1 else ' opacity="0"'
        css += f".s{i}{{animation:s{i} {LOOP}s infinite}}@keyframes s{i}{{0%,{a}%{{opacity:0}}{a + 1}%,{b}%{{opacity:1}}{b + 1}%,100%{{opacity:0}}}}\n"
        out.append(f'<text class="s{i}" x="{left:g}" y="{y}"{hidden}><tspan class="g">&gt;</tspan> {text}</text>')
    out.append(f'<text class="dim" x="{W - left:g}" y="{y}" text-anchor="end">{len(days)} days on the heap</text>')
    label = f"My contribution graph as a garbage-collected heap: {len(moved)} of the last {len(days)} days had contributions, and the {len(dead)} empty days are swept away."
    return frame(t, y + 20, "gc: contributions", label, css, "\n".join(out))


def render(data, today):
    return {f"{name}-{theme}.svg": image
            for theme, t in THEMES.items()
            for name, image in (("hero", hero(t, data, today)), ("heap", heap(t, data)))}


def check():
    days = [(i // 7, i % 7, (i * 7 % 11) % 5) for i in range(368)]
    moved = compact(days)
    slots = [w * 7 + wd for _, w, wd in moved]
    assert slots == list(range(len(moved))), "survivors must fill the heap with no gaps"
    assert all(w * 7 + wd <= d[0] * 7 + d[1] for d, w, wd in moved), "compaction only moves cells back"
    assert age(date(2024, 3, 6), date(2026, 12, 29)) == "2 years, 9 months"
    assert age(date(2024, 3, 6), date(2025, 3, 6)) == "1 year"
    for levels in (days, [(w, d, 0) for w, d, _ in days], [(w, d, 4) for w, d, _ in days]):
        data = dict(since=date(2024, 3, 6), repos=1, total=1234, days=levels)
        for name, image in render(data, date(2026, 12, 29)).items():
            xml.dom.minidom.parseString(image)
            if name.startswith("heap"):
                assert image.count('class="l"') + image.count('class="d"') == len(days)
    # Every image the README points at must be one this script draws, and the other way round.
    readme = pathlib.Path(__file__).with_name("README.md").read_text()
    assert set(re.findall(r"/output/([\w-]+\.svg)", readme)) == set(render(data, date(2026, 12, 29))), "README and images differ"
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check()
    elif len(sys.argv) == 2:
        out = pathlib.Path(sys.argv[1])
        out.mkdir(parents=True, exist_ok=True)
        for name, image in render(fetch(), date.today()).items():
            (out / name).write_text(image)
            print(out / name, len(image))
    else:
        sys.exit(__doc__)
