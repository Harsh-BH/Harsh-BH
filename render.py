#!/usr/bin/env python3
"""Draws every animated SVG on my profile. Stdlib only.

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


def svg(t, w, h, label, css, body):
    """Everything is visible without animation; motion is only added on top."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
<style>
text{{font:13px {FONT};fill:{t['fg']};white-space:pre}}
.dim{{fill:{t['dim']}}}.k{{fill:{t['blue']};font-weight:600}}.g{{fill:{t['green']}}}.c{{fill:{t['cyan']}}}.p{{fill:{t['purple']}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t['bg']}" stroke="{t['line']}"/>
{body}
</svg>
"""


def frame(t, height, title, label, css, body):
    """A terminal window."""
    return svg(t, W, height, label, css, f"""<path d="M1 32V10.5A9.5 9.5 0 0 1 10.5 1H{W - 10.5}A9.5 9.5 0 0 1 {W - 1} 10.5V32Z" fill="{t['bar']}"/>
<circle cx="20" cy="16.5" r="5.5" fill="{t['red']}"/><circle cx="38" cy="16.5" r="5.5" fill="{t['amber']}"/><circle cx="56" cy="16.5" r="5.5" fill="{t['green']}"/>
<text class="dim" x="{W / 2}" y="21" text-anchor="middle">{escape(title)}</text>
{body}""")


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


# --- Project cards: 410 wide, so two fit side by side on a desktop and one on a phone. ---

CW, CH = 410, 168
LANG = {"Go": "cyan", "C++": "red", "Python": "amber", "PyTorch": "amber"}


def rect(x, y, w, h, fill, cls="", style="", rx=3, more=""):
    return f'<rect class="{cls}" style="{style}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}" {more}/>'


def text(x, y, s, cls="", style="", anchor="start"):
    return f'<text class="{cls}" style="{style}" x="{x:g}" y="{y:g}" text-anchor="{anchor}">{escape(s)}</text>'


def pill(t, x, y, w, h, s, cls="", colour="line", style=""):
    return (f'<g class="{cls}" style="{style}"><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h}" rx="{h / 2:g}" fill="{t["bar"]}" stroke="{t[colour]}" stroke-width="1.5"/>'
            + text(x + w / 2, y + h / 2 + 4, s, "s", anchor="middle") + "</g>")


def card(t, name, lang, tagline, css, body):
    assert len(tagline) <= 51, f"{name}: tagline runs off the card"
    css = f""".s{{font-size:11px}}.fb{{transform-box:fill-box;transform-origin:left}}.mid{{transform-box:fill-box;transform-origin:center}}
{css}"""
    return svg(t, CW, CH, f"{name}, {lang}. {tagline}", css, "\n".join(
        [text(18, 28, name, style="font-size:15px;font-weight:700"),
         text(392, 28, lang, "dim", "font-size:12px", "end"),
         f'<circle cx="{392 - len(lang) * 7.3 - 9:.0f}" cy="24" r="4.5" fill="{t[LANG[lang.rstrip("0123456789")]]}"/>',
         *body, text(18, 152, tagline, "dim", "font-size:12px")]))


def sentinel(t):
    """Four programs run at once; the one that calls ptrace() is killed (it is in neither syscall allowlist)."""
    out = []
    for i, (code, ok) in enumerate((("hello.py", 1), ("sort.cpp", 1), ("ptrace()", 0), ("dp.py", 1))):
        x, d, c = 18 + i * 97, f"animation-delay:{i * .25}s", "green" if ok else "red"
        out += [f'<g class="{"" if ok else "shake"}" style="{d}">',
                rect(x, 46, 83, 82, "none", rx=6, more=f'stroke="{t["dim"]}" stroke-dasharray="4 3"'),
                text(x + 41.5, 72, code, "s job", d, "middle"),
                rect(x + 10, 84, 63, 5, t["line"]),
                rect(x + 10, 84, 63 if ok else 36, 5, t[c], "fb run", d),
                text(x + 41.5, 112, "exit 0" if ok else "killed", "s end", f"{d};fill:{t[c]};font-weight:700", "middle"), "</g>"]
    css = """.job{animation:job 6s infinite}.run{animation:run 6s infinite}.end{animation:end 6s infinite}.shake{animation:shake 6s infinite}
@keyframes job{0%{opacity:0;transform:translateY(-14px)}7%,92%{opacity:1;transform:none}99%,100%{opacity:0}}
@keyframes run{0%,8%{transform:scaleX(0)}42%,92%{transform:none;opacity:1}99%,100%{opacity:0}}
@keyframes end{0%,42%{opacity:0}45%,92%{opacity:1}99%,100%{opacity:0}}
@keyframes shake{0%,42%{transform:none}44%{transform:translateX(-4px)}46%{transform:translateX(4px)}48%{transform:translateX(-2px)}50%,100%{transform:none}}"""
    return card(t, "Sentinel", "Go", "Runs code you don't trust, one sandbox each", css, out)


def collector(t):
    """A generational collection: bump-allocate, drop the dead, promote the survivors."""
    keep = [2, 5, 9, 14, 16, 21]
    out = [rect(18, 46, 178, 82, "none", rx=6, more=f'stroke="{t["line"]}" stroke-width="1.5"'),
           rect(214, 46, 178, 82, "none", rx=6, more=f'stroke="{t["line"]}" stroke-width="1.5"'),
           text(27, 60, "young", "s dim"), text(223, 60, "old", "s dim")]
    slot = lambda x, i: (x + i % 8 * 20.5, 68 + i // 8 * 19)
    out += [rect(*slot(223, i), 15, 14, t["purple"]) for i in range(10)]
    for i in range(24):
        x, y = slot(27, i)
        d = f"animation-delay:{i * .06:.2f}s"
        if i in keep:
            tx, ty = slot(223, 10 + keep.index(i))
            out.append(rect(x, y, 15, 14, t["green"], "keep", f"{d};--x:{tx - x:g}px;--y:{ty - y:g}px"))
        else:
            out.append(rect(x, y, 15, 14, t["blue"], "drop", d))
    css = f""".keep{{animation:keep 7s ease-in-out infinite}}.drop{{animation:drop 7s infinite}}
@keyframes keep{{0%{{opacity:0}}3%,50%{{opacity:1;transform:none}}64%,88%{{opacity:1;transform:translate(var(--x),var(--y))}}94%,100%{{opacity:0;transform:translate(var(--x),var(--y))}}}}
@keyframes drop{{0%{{opacity:0}}3%,30%{{opacity:1;fill:{t['blue']}}}36%{{opacity:1;fill:{t['red']}}}44%,100%{{opacity:0;fill:{t['red']}}}}}"""
    return card(t, "garbage-collector", "C++20", "Five garbage collectors behind one heap", css, out)


def headroom(t):
    """Peak VRAM at 512 concurrent sequences, from RESULTS_FINAL.md 3.3 and 3.6. MHA tops out at 256."""
    full, limit = 268, 6144
    out = []
    for i, (name, mib, colour) in enumerate((("MHA", limit, "red"), ("GQA", 4103, "blue"), ("MQA", 3335, "purple"), ("SWA", 3145, "green"))):
        y, oom = 48 + i * 21, mib == limit
        out += [text(18, y + 11, name, "s", "font-weight:700"), rect(50, y, full, 14, t["line"]),
                rect(50, y, full * mib / limit, 14, t[colour], "fb fill" + (" oom" if oom else "")),
                text(392, y + 11, "OOM" if oom else f"{mib:,} MiB", "s val", f"fill:{t[colour]};font-weight:700", "end")]
    css = """.fill{animation:fill 6s cubic-bezier(.3,0,.4,1) infinite}.oom{animation:fill 6s cubic-bezier(.3,0,.4,1) infinite,oom 6s infinite}.val{animation:val 6s infinite}
@keyframes fill{0%,4%{transform:scaleX(0)}45%,94%{transform:none}100%{transform:scaleX(0)}}
@keyframes oom{0%,44%,52%,60%,100%{opacity:1}48%,56%{opacity:.25}}
@keyframes val{0%,42%{opacity:0}47%,92%{opacity:1}97%,100%{opacity:0}}"""
    return card(t, "headroom", "PyTorch", "512 sequences on one 6 GB GPU. Which ones fit?", css, out)


def crucible(t):
    out, x = [], 18
    nodes = (("model", 70), ("build", 70), ("smoke test", 90), ("reward", 70))
    gap = (374 - sum(w for _, w in nodes)) / 3
    out.append(f'<path class="flow" d="M357 78V118H53V84" fill="none" stroke="{t["green"]}" stroke-width="1.5" stroke-dasharray="5 4"/><path d="M48 90L53 82L58 90Z" fill="{t["green"]}"/>')
    for i, (name, w) in enumerate(nodes):
        if i:
            out.append(f'<path class="flow" d="M{x - gap:g} 67H{x:g}" stroke="{t["dim"]}" stroke-width="1.5" stroke-dasharray="5 4"/>')
        out.append(pill(t, x, 53, w, 28, name, "node", "amber" if i < 3 else "green", f"animation-delay:{i * .7}s"))
        x += w + gap
    out += [rect(176, 108, 58, 20, t["bg"]), text(205, 122, "learn", "s g", anchor="middle"),
            text(357, 48, "+1", "s g plus", "font-weight:700", "middle")]
    css = """.flow{animation:flow .9s linear infinite}@keyframes flow{to{stroke-dashoffset:-9}}
.node{animation:node 4.2s infinite}@keyframes node{0%,100%{opacity:.6}6%,22%{opacity:1}40%{opacity:.6}}
.plus{animation:plus 4.2s 2.2s infinite both}@keyframes plus{0%{opacity:0;transform:translateY(8px)}10%{opacity:1}30%,100%{opacity:0;transform:translateY(-6px)}}"""
    return card(t, "crucible", "Python", "Trains models by building what they write", css, out)


def memora(t):
    """A retracted fact and its edge leave the graph (valid_to filtering); the new one takes over."""
    line = lambda x, y, cls: f'<path class="{cls}" d="M205 88L{x} {y}" stroke="{t["dim"]}" stroke-width="1.5"/>'
    out = [line(114, 60, ""), line(114, 116, ""), line(284, 60, "old"), line(284, 116, "new"),
           pill(t, 18, 48, 96, 24, "writes Go", "", "blue"), pill(t, 18, 104, 96, 24, "runs Arch", "", "blue"),
           pill(t, 284, 48, 108, 24, "likes tea", "old", "red"), pill(t, 284, 104, 108, 24, "likes coffee", "new", "green"),
           pill(t, 172, 74, 66, 28, "user", "", "purple")]
    css = """.old{animation:old 6s infinite}.new{animation:new 6s infinite}
@keyframes old{0%,30%{opacity:1}36%{opacity:.3}40%{opacity:1}48%,90%{opacity:.08}100%{opacity:1}}
@keyframes new{0%,46%{opacity:0}56%,90%{opacity:1}100%{opacity:0}}"""
    return card(t, "Memora", "Go", "Agent memory that lets go of stale facts", css, out)


def voice(t):
    """Claude talks, you cut in, Claude stops."""
    def bars(a, b, colour):
        return "".join(rect(18 + i * 8.2, 94 - h / 2, 4.5, h, t[colour], "mid bar", f"animation-delay:-{i * 37 % 100 / 100}s", 2)
                       for i in range(a, b) for h in [14 + (i * 29 % 17) * 2.6])
    out = [f'<g class="a mid">{bars(0, 26, "purple")}</g>', f'<g class="b mid">{bars(27, 46, "amber")}</g>',
           text(18, 56, "claude", "s p la", "font-weight:700"), text(392, 56, "you", "s lb", f"fill:{t['amber']};font-weight:700", "end")]
    css = """.bar{animation:bar .5s ease-in-out infinite alternate}@keyframes bar{from{transform:scaleY(.35)}}
.a{animation:a 6s infinite}.b{animation:b 6s infinite}.la{animation:la 6s infinite}.lb{animation:lb 6s infinite}
@keyframes a{0%,48%{transform:none;opacity:1}51%,94%{transform:scaleY(.07);opacity:.5}100%{transform:none;opacity:1}}
@keyframes b{0%,46%{transform:scaleY(.07);opacity:.5}49%,92%{transform:none;opacity:1}97%,100%{transform:scaleY(.07);opacity:.5}}
@keyframes la{0%,48%{opacity:1}51%,94%{opacity:.35}100%{opacity:1}}@keyframes lb{0%,46%{opacity:.35}49%,92%{opacity:1}97%,100%{opacity:.35}}"""
    return card(t, "claude-voice", "Python", "Talk to Claude Code, and cut in any time", css, out)


def cirun(t):
    out, css = [], ""
    stages = ((18, ["compile"]), (157, ["unit", "asan", "tsan"]), (296, ["package", "deploy"]))
    ys = lambda jobs: [87 - 14 * (len(jobs) - 1) + 28 * i for i in range(len(jobs))]
    for (x1, j1), (x2, j2) in zip(stages, stages[1:]):
        out += [f'<path d="M{x1 + 96} {a}C{x1 + 118} {a} {x2 - 22} {b} {x2} {b}" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>' for a in ys(j1) for b in ys(j2)]
    for i, (x, jobs) in enumerate(stages):
        a = 4 + i * 24
        css += f".j{i} rect{{animation:j{i} 6s infinite}}@keyframes j{i}{{0%,{a}%{{stroke:{t['line']};fill:{t['bar']}}}{a + 3}%,{a + 19}%{{stroke:{t['amber']};fill:{t['bar']}}}{a + 23}%,94%{{stroke:{t['green']};fill:{t['cells'][1]}}}100%{{stroke:{t['line']};fill:{t['bar']}}}}}\n"
        out += [pill(t, x, y - 11, 96, 22, job, f"j{i}", "green") for job, y in zip(jobs, ys(jobs))]
    return card(t, "cirun", "C++23", "A CI runner on your laptop, jobs in parallel", css, out)


def aula(t):
    """One key press ripples out across the board, like `aula-f75 react ripple`."""
    out = []
    for r in range(5):
        for c in range(15):
            d = ((c - 5) ** 2 + ((r - 2) * 1.1) ** 2) ** .5
            out.append(rect(18 + c * 20.6, 46 + r * 16.8, 17, 13.5, t["cells"][0], "key", f"animation-delay:{d * .13:.2f}s"))
    out += [rect(334, 46, 58, 58, t["bar"], rx=6, more=f'stroke="{t["dim"]}" stroke-width="1.5"'), text(363, 70, "F75", "s", "font-weight:700", "middle")]
    out += [rect(345 + i * 8, 78, 4.5, 18, t[c], "eq", f"animation-delay:-{i * .37:.2f}s", 1) for i, c in enumerate(("red", "amber", "green", "cyan", "purple"))]
    css = f""".key{{animation:key 3.4s infinite}}@keyframes key{{0%,28%,100%{{fill:{t['cells'][0]}}}4%{{fill:{t['cyan']}}}9%{{fill:{t['blue']}}}15%{{fill:{t['purple']}}}21%{{fill:{t['red']}}}}}
.eq{{transform-box:fill-box;transform-origin:bottom;animation:eq .6s ease-in-out infinite alternate}}@keyframes eq{{from{{transform:scaleY(.25)}}}}"""
    return card(t, "aula-f75-linux", "Python", "My keyboard's Windows driver, redone for Linux", css, out)


def awards(t, items):
    """Two results side by side, with a glint passing over them."""
    out = [f'<path d="M{CW / 2} 18V66" stroke="{t["line"]}" stroke-width="1.5"/>']
    for i, (big, small, colour) in enumerate(items):
        x = CW / 4 + i * CW / 2
        out += [text(x, 41, big, "big", f"animation-delay:{i * .5}s;fill:{t[colour]};font-size:20px;font-weight:700", "middle"),
                text(x, 63, small, "dim", "font-size:11.5px", "middle")]
    css = ".big{animation:big 3s ease-in-out infinite}@keyframes big{0%,60%,100%{opacity:1}80%{opacity:.55}}"
    return svg(t, CW, 84, ". ".join(f"{a}: {b}" for a, b, _ in items), css, "\n".join(out))


def link(t, name, colour):
    w = round(len(name) * 7.83 + 44)
    return svg(t, w, 34, name, ".dot{animation:dot 2.4s ease-in-out infinite}@keyframes dot{50%{opacity:.3}}",
               f'<circle class="dot" cx="17" cy="17" r="4.5" fill="{t[colour]}"/>' + text(30, 21.5, name))


LINKS = dict(portfolio="green", linkedin="blue", kaggle="cyan", medium="purple", email="red")
CARDS = {"sentinel": sentinel, "garbage-collector": collector, "headroom": headroom, "crucible": crucible,
         "memora": memora, "claude-voice": voice, "cirun": cirun, "aula-f75-linux": aula}
AWARDS = {"awards-1": (("Gold", "Inter IIT Tech Meet 13.0", "amber"), ("Finalist", "Amex Campus Challenge '26", "cyan")),
          "awards-2": (("Top 3,000", "Amazon ML Summer School", "green"), ("Expert", "Codeforces, peak 1606", "purple"))}


def render(data, today):
    out = {}
    for theme, t in THEMES.items():
        images = {"hero": hero(t, data, today), "heap": heap(t, data)}
        images |= {name: draw(t) for name, draw in CARDS.items()}
        images |= {name: awards(t, items) for name, items in AWARDS.items()}
        images |= {f"link-{name}": link(t, name, colour) for name, colour in LINKS.items()}
        out |= {f"{name}-{theme}.svg": image for name, image in images.items()}
    return out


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
