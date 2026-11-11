r"""Render a campaign (campaign.json with a "sequence" block) as a branded PDF to share with the team.

  python build_pdf.py campaign.json                       # writes "<name> - Email Sequence.pdf" next to campaign.json
  python build_pdf.py campaign.json --out "My file.pdf"

Needs Microsoft Edge or Google Chrome (headless print). The HTML source is kept next to the PDF.
Layout: cover, how the sequence runs (cadence + rules), every subject line, one letter per page by track, checklist.
"""
import argparse
import base64
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
LOGO = HERE.parent / "assets" / "logo.png"
BROWSERS = [
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def find_browser():
    for p in BROWSERS:
        if Path(p).exists():
            return p
    for name in ("msedge", "google-chrome", "chrome", "chromium", "chromium-browser"):
        if shutil.which(name):
            return shutil.which(name)
    sys.exit("No Edge or Chrome found for PDF printing. Open the .html file in a browser and print to PDF instead.")


def merge(s):
    """Escape text, then show GHL merge fields as chips."""
    s = html.escape(s.replace("{first_name}", "{{contact.first_name}}").replace("{company}", "{{contact.company_name}}"))
    return re.sub(r"\{\{contact\.(\w+)\}\}", r'<span class="mf">{{contact.\1}}</span>', s)


CSS = """
@page { size: A4; margin: 16mm 17mm 16mm; @bottom-left { content: "FOOTER · Working document"; font: 600 6.5pt Montserrat, Arial; color: #9a9a9d; letter-spacing: .08em; }
        @bottom-right { content: counter(page); font: 700 7pt Montserrat, Arial; color: #DE1217; } }
@page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
* { box-sizing: border-box; margin: 0; padding: 0; }
:root { --red:#DE1217; --ink:#000; --tuna:#363637; --muted:#6b6b6d; --soft:#9a9a9d; --line:#e4e4e6; --wash:#f6f6f6; }
body { font-family: Montserrat, Arial, sans-serif; color: var(--tuna); font-size: 9pt; line-height: 1.55; }
.cover { height: 263mm; display: flex; flex-direction: column; page-break-after: always; }
.cover .logo { height: 11mm; align-self: flex-start; }
.cover .mid { margin-top: 58mm; }
.kicker { font-size: 7.5pt; letter-spacing: .18em; text-transform: uppercase; color: var(--red); font-weight: 700; margin-bottom: 4mm; }
h1 { font-family: Anton, Impact, sans-serif; font-weight: 400; font-size: 44pt; line-height: 1; color: var(--ink); }
.cover .lede { font-size: 11pt; margin-top: 7mm; max-width: 145mm; }
.facts { margin-top: auto; display: grid; grid-template-columns: repeat(4, 1fr); border-top: 1.2px solid var(--ink); }
.facts div { padding: 4mm 3mm 0 0; }
.facts b { display: block; font-family: Anton, Impact, sans-serif; font-weight: 400; font-size: 22pt; color: var(--ink); line-height: 1.1; }
.facts span { font-size: 7pt; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); font-weight: 600; }
.cover .date { margin-top: 8mm; font-size: 7.5pt; color: var(--muted); }
h2 { font-family: Anton, Impact, sans-serif; font-weight: 400; font-size: 24pt; line-height: 1.05; color: var(--ink); margin-bottom: 2mm; }
h3 { font-size: 7.5pt; letter-spacing: .16em; text-transform: uppercase; color: var(--ink); font-weight: 700; margin: 7mm 0 2.5mm; }
.sub { color: var(--muted); margin-bottom: 5mm; }
table.grid { width: 100%; border-collapse: collapse; }
.grid th { text-align: left; font-size: 6.8pt; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); font-weight: 600; padding: 1.8mm 3mm 1.8mm 0; border-bottom: 1.2px solid var(--ink); }
.grid td { padding: 1.8mm 3mm 1.8mm 0; border-bottom: 1px solid var(--line); vertical-align: top; }
.grid td.s { color: var(--ink); font-weight: 600; }
ul.rules { list-style: none; }
ul.rules li { padding: 1.6mm 0 1.6mm 5mm; border-bottom: 1px solid var(--line); position: relative; }
ul.rules li::before { content: ""; position: absolute; left: 0; top: 3.4mm; width: 2mm; height: 2mm; background: var(--red); }
ul.rules b { color: var(--ink); }
.track { page-break-before: always; }
.track .bar { border-top: 3px solid var(--red); padding-top: 4mm; margin-bottom: 6mm; }
.letter { page-break-inside: avoid; margin-bottom: 8mm; }
.lhead { display: flex; align-items: baseline; gap: 3mm; border-bottom: 1.2px solid var(--ink); padding-bottom: 1.5mm; margin-bottom: 2.5mm; }
.day { font-family: Anton, Impact, sans-serif; font-size: 15pt; color: var(--red); line-height: 1; }
.role { font-size: 7pt; letter-spacing: .14em; text-transform: uppercase; font-weight: 700; color: var(--ink); }
.id { margin-left: auto; font-size: 6.8pt; color: var(--soft); letter-spacing: .06em; }
table.meta { width: 100%; border-collapse: collapse; margin-bottom: 2.5mm; }
.meta th { width: 23mm; text-align: left; font-size: 6.8pt; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); font-weight: 600; padding: 1mm 0; vertical-align: top; }
.meta td { padding: 1mm 0; }
.meta td.subj { font-weight: 700; color: var(--ink); font-size: 10pt; }
.meta td.pre { color: var(--tuna); font-style: italic; }
.att { background: #fdf0f0; border-left: 2px solid var(--red); padding: 2mm 3mm; font-size: 8pt; margin-bottom: 3mm; }
.body { background: var(--wash); padding: 4.5mm 5.5mm; }
.body p { margin-bottom: 2.6mm; }
.body p:last-child { margin-bottom: 0; }
.body p.ps { border-top: 1px dashed #cfcfd2; padding-top: 2.6mm; font-style: italic; }
.mf { margin: 0 .3mm; font-family: Consolas, monospace; font-size: 7.6pt; background: #fff; border: 1px solid var(--line); color: var(--red); padding: 0 1mm; white-space: nowrap; }
.lk { font-weight: 700; color: var(--red); }
.checks li { list-style: none; padding: 1.8mm 0 1.8mm 7mm; border-bottom: 1px solid var(--line); position: relative; }
.checks li::before { content: ""; position: absolute; left: 0; top: 2.4mm; width: 3mm; height: 3mm; border: 1.2px solid var(--ink); }
"""


def build(camp):
    seq = camp["sequence"]
    E = {e["id"]: e for e in camp["emails"]}
    links = seq.get("links", {})
    logo = "data:image/png;base64," + base64.b64encode(LOGO.read_bytes()).decode()
    tracks = seq["tracks"]

    def body_html(i, text):
        out = []
        for p in text.strip().split("\n\n"):
            p = merge(p)
            if i in links:
                p = re.sub(r"\[[^\]]+\]", f'<span class="lk">[link: {links[i]}]</span>', p)
            cls = ' class="ps"' if p.startswith("P.S.") else ""
            out.append(f"<p{cls}>{p.replace(chr(10), '<br>')}</p>")
        return "\n".join(out)

    def letter(L):
        e = E[L["id"]]
        note = f'<div class="att">{L["note"]}</div>' if L.get("note") else ""
        return f"""<section class="letter">
<div class="lhead"><span class="day">{L['day']}</span><span class="role">{L.get('role', '')}</span><span class="id">{L['id']} · {len(e['body'].replace('{first_name}', 'James').replace('{company}', 'Company Name').split())} words</span></div>
<table class="meta"><tr><th>From</th><td>{html.escape(camp.get('sender_display', 'The team'))}</td></tr>
<tr><th>Subject</th><td class="subj">{merge(e['subject'])}</td></tr>
<tr><th>Pre-header</th><td class="pre">{merge(e.get('preheader', ''))}</td></tr></table>
{note}<div class="body">{body_html(L['id'], e['body'])}</div></section>"""

    cad = "".join(f"<tr><td class='s'>{t['name']}</td><td>{len(t['letters'])}</td><td>{', '.join(L['day'] for L in t['letters'])}</td><td>{t.get('audience', '')}</td></tr>" for t in tracks)
    subj = "".join(f"<tr><td>{L['day']}</td><td>{t['name'].split(' /')[0]}</td><td class='s'>{merge(E[L['id']]['subject'])}</td></tr>" for t in tracks for L in t["letters"])
    rules = "".join(f"<li>{r}</li>" for r in seq.get("rules", []))
    checks = "".join(f"<li>{c}</li>" for c in seq.get("checklist", []))
    body = "".join(f"""<section class="track"><div class="bar"><div class="kicker">Track {n + 1} of {len(tracks)} · {t.get('audience', '')}</div><h2>{t['name']}</h2></div>
{''.join(letter(L) for L in t['letters'])}</section>""" for n, t in enumerate(tracks))
    n_letters = sum(len(t["letters"]) for t in tracks)
    css = CSS.replace("FOOTER", html.escape(seq.get("footer", camp.get("name", "Email sequence"))))
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(camp.get('name', 'Email sequence'))}</title>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Montserrat:ital,wght@0,400;0,600;0,700;1,400&display=swap" rel="stylesheet">
<style>{css}</style></head><body>
<section class="cover"><img class="logo" src="{logo}" alt="Logo">
<div class="mid"><div class="kicker">{seq.get('kicker', 'Outreach sequence')}</div><h1>{seq.get('title', 'Email sequence')}</h1>
<p class="lede">{seq.get('lede', '')}</p></div>
<div class="facts"><div><b>{n_letters}</b><span>Letters</span></div><div><b>{len(tracks)}</b><span>Tracks</span></div>
<div><b>{seq.get('days_span', '')}</b><span>Days, first to last</span></div><div><b>1</b><span>Ask per letter</span></div></div>
<p class="date">{seq.get('date', '')} · {seq.get('tool', 'GoHighLevel')} · Merge fields shown as <span class="mf">{{{{contact.first_name}}}}</span></p></section>
<section><div class="kicker">How the sequence runs</div><h2>{seq.get('overview_title', 'Tracks and cadence')}</h2>
<p class="sub">Every letter joins a conversation the reader is already having, offers one useful idea and asks for one small thing.</p>
<h3>Cadence</h3><table class="grid"><tr><th>Track</th><th>Letters</th><th>Send days</th><th>Audience</th></tr>{cad}</table>
{'<h3>Sending rules</h3><ul class="rules">' + rules + '</ul>' if rules else ''}</section>
<section style="page-break-before: always"><div class="kicker">The inbox view</div><h2>Every subject line</h2>
<p class="sub">Each subject makes one clear point and the letter delivers on it. The pre-header, shown with each letter, adds what the subject leaves out.</p>
<table class="grid"><tr><th>Day</th><th>Track</th><th>Subject</th></tr>{subj}</table></section>
{body}
{'<section class="track"><div class="bar"><div class="kicker">Before the first send</div><h2>Checklist</h2></div><ul class="checks">' + checks + '</ul></section>' if checks else ''}
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("campaign")
    ap.add_argument("--out")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    camp_path = Path(a.campaign).resolve()
    camp = json.loads(camp_path.read_text(encoding="utf-8"))
    out = Path(a.out).resolve() if a.out else camp_path.with_name(f"{camp.get('name', 'campaign')} - Email Sequence.pdf")
    src = out.with_suffix(".html")
    src.write_text(build(camp), encoding="utf-8")
    subprocess.run([find_browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={out}", src.as_uri()], check=True, capture_output=True)
    print(f"Wrote {out} ({out.stat().st_size // 1024} KB). Open it and check every page before sharing.")


if __name__ == "__main__":
    main()
