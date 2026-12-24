"""Builds the desk worksheet: one US Letter sheet, two sides. Run from the repo root:

    uv run --with segno --with zxing-cpp --with pillow python worksheet/build.py

The stops and times come from board/plan.json, so run board/board.py first after a change to the plan.
Needs Playwright's Chromium (npx playwright install chromium-headless-shell), pdftoppm and the brand repo at ../brand. It scans both QR codes from the finished PDF.
"""

import base64
import json
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path

import segno
import zxingcpp
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BRAND = ROOT.parent / "brand"
CHROMIUM = max(Path.home().glob("AppData/Local/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell.exe"))
PDF = HERE / "put-ai-to-work-worksheet.pdf"
NAVY, GREY, LINE, ROSE, GOLD = "#1f3461", "#4d576b", "#8a93a5", "#a02a60", "#7a5b0b"
LINKS = {"lessons": "go.ourjamaah.org/ai-lessons", "board": "go.ourjamaah.org/ai-board"}

stops = json.loads((ROOT / "board/plan.json").read_text(encoding="utf-8"))
stop = {s["id"]: s for s in stops}
parts = {}
for s in stops:
    if s["part"] and s["kind"] != "break":
        parts.setdefault(s["part"], []).append(s)
total = sum(s["min"] for s in stops)
assert total == 210


def icon(name, size, color):
    svg = (ROOT / f"board/icons/{name}.svg").read_text(encoding="utf-8")
    return svg.replace(
        "<svg ",
        f'<svg class="i" style="width:{size}pt;height:{size}pt;color:{color}" ',
        1,
    )


def qr(which):
    svg = segno.make("https://" + LINKS[which], error="m", micro=False).svg_inline(
        border=4, dark="#000", light="#fff", omitsize=True
    )
    return svg.replace("<svg ", '<svg class="qr" ', 1)


# ---- side 1: the day, drawn to scale
def day():
    out, x, w = [], 0, 548 / total
    blocks = [
        (p, ss[0]["at"], sum(s["min"] for s in ss), ss[0]["col"])
        for p, ss in parts.items()
    ]
    d, q = stop["dhuhr"], stop["questions"]
    blocks.insert(3, ("Dhuhr", d["at"], d["min"], d["col"]))
    blocks.append(("?", q["at"], q["min"], q["col"]))
    for name, at, mins, (pale, ink) in blocks:
        bw = mins * w
        small = 9 if name == "What's next" else 11 if bw < 80 else 14
        out.append(
            f'<div class="slot" style="left:{x:.1f}pt;width:{bw - 2:.1f}pt"><span class="at">{at}</span><div style="background:{ink};font-size:{small}pt">{escape(name)}</div><span>{mins}{" min" if bw > 40 else ""}</span></div>'
        )
        x += bw
    return "".join(out)


def map_svg():
    cx, cy, row, r = 274, 172, 21.5, 52
    out, lines = [], []
    names = list(parts)
    for side, col in ((-1, names[:2]), (1, names[2:])):
        x, y = cx + side * 72, 12
        anchor, tx = ("end", x - 15) if side < 0 else ("start", x + 15)
        for p in col:
            ss = (
                parts[p]
                + ([stop["dhuhr"]] if p == "Your website" else [])
                + ([stop["questions"]] if p == "What's next" else [])
            )
            ink = parts[p][0]["col"][1]
            top = y
            lines.append(
                f'<path d="M{cx} {cy}Q{(cx + x) / 2} {top - 4} {x} {top}" stroke="{ink}" stroke-width="4" fill="none"/><path d="M{x} {top}V{top + len(ss) * row + 2}" stroke="{ink}" stroke-width="2.5"/>'
            )
            meta = f'<tspan class="meta">{parts[p][0]["at"]}</tspan>'
            head = f"<tspan>{p}</tspan>"
            out.append(
                f'<text class="ph" x="{tx}" y="{top + 4}" text-anchor="{anchor}" fill="{ink}">'
                + (
                    f'{meta}<tspan dx="7">{p}</tspan>'
                    if side < 0
                    else f'{head}<tspan class="meta" dx="7">{parts[p][0]["at"]}</tspan>'
                )
                + "</text>"
            )
            out.append(f'<text class="m" x="{0 if side < 0 else 548}" y="{top + 4}" text-anchor="{"start" if side < 0 else "end"}">min</text>')
            for s in ss:
                y += row
                c = s["col"][1]
                do = s["kind"] == "do"
                out.append(
                    f'<circle cx="{x}" cy="{y + 2}" r="8.6" fill="{c if do else "#fff"}" stroke="{c}" stroke-width="1.6"/><text class="n" x="{x}" y="{y + 5.2}" text-anchor="middle" fill="{"#fff" if do else c}">{s["n"] or "?"}</text>'
                )
                out.append(
                    f'<text class="t" x="{tx}" y="{y + 6}" text-anchor="{anchor}">{escape(s["title"])}</text><text class="m" x="{0 if side < 0 else 548}" y="{y + 6}" text-anchor="{"start" if side < 0 else "end"}">{s["min"]}</text>'
                )
            y += row + 14
    me = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fbe3ee" stroke="{ROSE}" stroke-width="3"/><text x="{cx}" y="{cy + 5}" text-anchor="middle" fill="{ROSE}" style="font:800 30pt Nunito">You</text><text x="{cx}" y="{cy + 23}" text-anchor="middle" fill="{NAVY}" style="font:600 11px Figtree">The idea is yours</text>'
    return f'<svg class="map" viewBox="0 0 548 376">{"".join(lines)}{me}{"".join(out)}</svg>'


def field(label, lines=1):
    return f'<div class="field"><b>{label}</b>' + "<i></i>" * lines + "</div>"


front = f"""<section>
<header><div><h1>Put AI to Work</h1><p>Saturday, January 30, 2027. The apps will change. The ideas last.</p></div>{(BRAND / "dist/logo-horizontal-color.svg").read_text(encoding="utf-8").replace("<svg ", '<svg class="logo" ', 1)}</header>
<div class="day">{day()}</div>
{map_svg()}
<p class="key"><span class="dot full"></span>You do it <span class="dot"></span>Watch and listen <em>The numbers match the board.</em></p>
<div class="foot">
<div class="help"><h2 style="color:{ROSE}">You're in charge</h2>
<p>{icon("stop-circle", 17, ROSE)}<span><b>Press stop</b> any time.</span></p>
<p>{icon("arrow-counter-clockwise", 17, ROSE)}<span>Say <b>“go back”</b> or <b>“what happened?”</b></span></p>
<p>{icon("hand-palm", 17, ROSE)}<span>It must ask you before it <b>sends, deletes, pays or publishes</b>.</span></p>
<p>{icon("users-three", 17, ROSE)}<span><b>Stuck?</b> Raise your hand. A helper comes to you.</span></p></div>
<div class="code">{qr("board")}<b>Today's board</b><span>go.ourjamaah.org/<br>ai-board</span></div>
<div class="code">{qr("lessons")}<b>Lessons to copy</b><span>go.ourjamaah.org/<br>ai-lessons</span></div>
</div>
<div class="wifi"><b>Wi-Fi</b><i></i><b>Password</b><i></i></div>
</section>"""

WORDS = [
    ("Chat", "AI on a web page. It answers you."),
    ("Agent", "AI on your computer. It does the job while you watch."),
    ("Bot", "AI on a computer that stays on. It works alone, then reports."),
    ("Project", "A folder for one kind of work."),
    ("Thread", "One chat about one thing. A new one knows nothing about you."),
    ("AGENTS.md", "A file with your rules. Your agent reads it first."),
    ("Skill", "Saved instructions your agent uses again."),
    ("Workflow", "A job that runs by itself, every day or week."),
    ("Host", "The computer your website lives on. It's always on."),
    ("Domain", "The address people type."),
    ("GitHub", "Keeps every version of your work. Try it at home."),
]
SAY = [
    "Interview me about my idea. Ask one question at a time.",
    "Look first. Don't change anything.",
    "I like this. I don't like that. Change it.",
    "Teach me the idea behind what you just did.",
]
G, P = "#0f6b65", "#b9d8d3"
rect = lambda x, y, w, h, c: (
    f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
)
DESIGN = [
    (
        "Contrast",
        "What stands out",
        rect(4, 6, 22, 28, "#dcefec")
        + rect(8, 17, 14, 6, P)
        + rect(32, 6, 22, 28, G)
        + rect(36, 17, 14, 6, "#fff"),
    ),
    (
        "White space",
        "Room to breathe",
        "".join(rect(4 + c * 8, 5 + r * 8, 7, 7, P) for r in range(4) for c in range(3))
        + rect(38, 13, 14, 14, G),
    ),
    (
        "Hierarchy",
        "What you read first",
        rect(6, 6, 46, 12, G) + rect(6, 22, 34, 5, P) + rect(6, 30, 24, 4, P),
    ),
    (
        "Grid",
        "Things line up",
        "".join(
            rect(x, y, 8, 8, P)
            for x, y in ((3, 7), (14, 4), (5, 18), (16, 16), (2, 28), (14, 29))
        )
        + "".join(
            rect(33 + c * 11, 5 + r * 11, 9, 9, G) for r in range(3) for c in range(2)
        ),
    ),
]


def h(text, color, at=None):
    return f'<h2 style="color:{color}">{text}{f"<small>Stop {stop[at]["n"]}</small>" if at else ""}</h2>'


violet, blue, green, orange = (parts[p][0]["col"][1] for p in parts)
back = f"""<section class="back">
<div class="cols"><div>
{h("My boring job", violet, "job")}
{field("The job I want AI to do for me", 2)}
<p class="hint">At stop {stop["page"]["n"]}, your agent asks you the rest:</p>
{field("What do I want?")}{field("What does it need to know?")}{field("Which computer and tools?")}{field("What must it never do alone?")}{field("How will I check?")}
{h("My website", green, "plan")}
{field("Who is it for?")}{field("What should it say?", 2)}{field("My link")}
{h("After today", orange, "path")}
<p class="pick"><span></span>Everyday work <span></span>Websites <span></span>Software</p>
{field("One person I'll help first")}
</div><div>
{h("Words to know", blue)}
<dl>{"".join(f"<dt>{a}</dt><dd>{b}</dd>" for a, b in WORDS)}</dl>
{h("Words for how it looks", green, "words")}
<div class="design">{"".join(f'<div><svg viewBox="0 0 58 40">{s}</svg><p><b>{a}</b>{b}</p></div>' for a, b, s in DESIGN)}</div>
{h("Say this to your agent", GOLD)}
<ul>{"".join(f"<li>“{s}”</li>" for s in SAY)}</ul>
</div></div>
<div class="band"><b>Keep practicing:</b> know what you want, explain it clearly, check the work.<br>Stuck at home? You have one free call, up to 30 minutes, by February 13, 2027: <b>salam@ourjamaah.org</b></div>
</section>"""

faces = "".join(
    f"@font-face{{font-family:{n};src:url(data:font/ttf;base64,{base64.b64encode((BRAND / f'fonts/{n}.ttf').read_bytes()).decode()});font-weight:100 1000}}"
    for n in ("Nunito", "Figtree")
)
CSS = f"""@page{{size:8.5in 11in;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}
body{{font:11pt/14pt Figtree;color:{NAVY};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
section{{position:relative;width:612pt;height:792pt;padding:30pt 32pt;overflow:hidden;break-after:page}}section:last-child{{break-after:auto}}
h1{{font:800 32pt/34pt Nunito;letter-spacing:-.02em}}h2{{font:800 15pt/18pt Nunito}}h2 small{{font:600 9.5pt Figtree;color:{GREY};margin-left:6pt}}
header{{display:flex;justify-content:space-between;align-items:flex-start}}header p{{font-size:12pt;line-height:18pt}}.logo{{height:28pt;width:auto;margin-top:4pt}}
.day{{position:relative;height:62pt;margin-top:14pt}}.slot{{position:absolute;font-size:9.5pt;line-height:14pt;white-space:nowrap}}.slot .at{{font-weight:700}}.slot div{{height:30pt;line-height:30pt;color:#fff;font-family:Nunito;font-weight:800;text-align:center;border-radius:4pt}}
.map{{display:block;width:548pt;height:376pt;margin-top:16pt;overflow:visible}}.ph{{font:800 15px Nunito}}.meta{{font:600 10.5px Figtree;fill:{GREY}}}.n{{font:700 9px Figtree}}.t{{font:500 11.5px Figtree;fill:{NAVY}}}.m{{font:600 10px Figtree;fill:{GREY}}}
.key{{font-size:10pt;margin-top:8pt;display:flex;align-items:center;gap:6pt}}.key em{{font-style:normal;color:{GREY};margin-left:auto}}.dot{{width:11pt;height:11pt;border:1.5pt solid {NAVY};border-radius:50%}}.dot+.dot,.key .dot:nth-of-type(2){{margin-left:12pt}}.full{{background:{NAVY}}}
.foot{{display:flex;gap:16pt;margin-top:12pt;border-top:1pt solid {LINE};padding-top:12pt}}.help{{flex:1}}.help p{{display:flex;gap:8pt;margin-top:6pt;align-items:flex-start}}.i{{flex:none;fill:currentColor}}
.code{{width:104pt;text-align:center;font-size:9.5pt;line-height:12pt}}.code b{{display:block;font-size:11pt;line-height:14pt}}.qr{{display:block;width:92pt;height:92pt;margin:-6pt auto 0}}
.wifi{{position:absolute;left:32pt;right:32pt;bottom:30pt;display:flex;gap:8pt;align-items:flex-end}}.wifi i{{flex:1;border-bottom:1pt solid {LINE}}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:26pt}}.cols h2:not(:first-child){{margin-top:15pt}}
.field b{{display:block;font-size:10.5pt;font-weight:600;line-height:13pt;margin-top:6pt}}.field i{{display:block;height:25pt;border-bottom:1pt solid {LINE}}}.hint{{margin-top:9pt;color:{GREY};font-size:10.5pt}}
.pick{{display:flex;align-items:center;gap:5pt;margin-top:7pt}}.pick span{{width:11pt;height:11pt;border:1.3pt solid {NAVY};border-radius:2pt}}.pick span:not(:first-child){{margin-left:9pt}}
dl{{display:grid;grid-template-columns:64pt 1fr;column-gap:8pt;row-gap:6pt;margin-top:7pt;font-size:11pt;line-height:14pt}}dt{{font-weight:700}}
.design{{display:grid;grid-template-columns:1fr 1fr;gap:9pt 8pt;margin-top:8pt}}.design div{{display:flex;gap:7pt;align-items:center}}.design svg{{width:52pt;height:36pt;border:.75pt solid {LINE};flex:none}}.design p{{font-size:10pt;line-height:12pt}}.design b{{display:block;font-size:10.5pt}}
ul{{list-style:none;margin-top:7pt;display:grid;gap:5pt}}li{{background:#fff3cf;border-radius:4pt;padding:5pt 8pt;font-weight:500}}
.band{{position:absolute;left:32pt;right:32pt;bottom:28pt;border-top:1pt solid {LINE};padding-top:8pt;font-size:11pt;line-height:16pt;text-align:center}}"""

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    page = Path(tmp) / "w.html"
    page.write_text(
        f"<!doctype html><html lang='en'><meta charset='utf-8'><title>Put AI to Work: worksheet</title><style>{faces}{CSS}</style>{front}{back}",
        encoding="utf-8",
    )
    subprocess.run(
        [
            CHROMIUM,
            "--headless",
            "--disable-gpu",
            f"--user-data-dir={tmp}/p",
            "--no-pdf-header-footer",
            f"--print-to-pdf={PDF}",
            page.as_uri(),
        ],
        check=True,
        capture_output=True,
        timeout=60,
    )
shots = HERE / "shots"
shots.mkdir(exist_ok=True)
subprocess.run(
    ["pdftoppm", "-r", "200", "-png", str(PDF), str(shots / "side")], check=True
)
sides = sorted(shots.glob("side-*.png"))
if len(sides) != 2:
    sys.exit(f"{len(sides)} pages instead of 2")
found = {r.text for r in zxingcpp.read_barcodes(Image.open(sides[0]).convert("L"))}
if found != {"https://" + v for v in LINKS.values()}:
    sys.exit(f"QR codes read as {found}")
print("2 sides, both QR codes scan:", PDF)
