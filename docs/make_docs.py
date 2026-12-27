#!/usr/bin/env python3
"""Generates the website (site/index.html, site/tutorial.html, site/demo.html)
and the print version of the tutorial (docs/tutorial.print.html -> tutorial.pdf).

Look: LOWK (navy, pink, lime, monospace headings, square corners, hard shadows).
The hero of the site is the device page itself, running in demo mode.
"""
import os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/f0q/lowk-hands-chords"
DOWNLOAD_URL = REPO + "/raw/main/site/HandChords.zip"      # binary uploads to the host are not automated yet
IMG_WEB = "https://raw.githubusercontent.com/f0q/lowk-hands-chords/main/docs/img/"
IMG_PRINT = "file://" + ROOT + "/docs/img/"

def hand(T, I, M, R, P, side, size=60):
    """Finger pictogram. Drawn as a right hand in the mirror view; flipped for the left hand."""
    on = "hl" if side == "L" else "hr"
    c = lambda v: on if v else "ho"
    def finger(x, h, v):
        hh = h if v else 7
        return f'<rect class="{c(v)}" x="{x}" y="{41-hh}" width="6.6" height="{hh+4}"/>'
    th = 20 if T else 8
    parts = [
        f'<rect class="{c(T)}" x="-3.3" y="{-th}" width="6.6" height="{th+4}" transform="translate(17,56) rotate(-58)"/>',
        finger(15, 25, I), finger(23.2, 29, M), finger(31.4, 26, R), finger(39.6, 20, P),
        '<rect class="hp" x="13.5" y="39" width="34" height="27"/>',
    ]
    flip = ' transform="translate(60,0) scale(-1,1)"' if side == "L" else ""
    g = f'<g{flip}>{"".join(parts)}</g>'
    if size is None: return g
    return f'<svg class="hand" width="{size}" height="{size*72//60}" viewBox="0 0 60 72" aria-hidden="true">{g}</svg>'

def use(ref, size):
    """A pictogram drawn once in <defs> and referenced, to keep long pages small."""
    return f'<svg class="hand" width="{size}" height="{size*72//60}" aria-hidden="true"><use href="#{ref}"/></svg>'

LEFT = [  # T I M R P, numeral, C major, A minor, how
    ((0,1,0,0,0), "I",   "C",    "Am",   "1 finger"),
    ((0,1,1,0,0), "II",  "Dm",   "Bdim", "2 fingers"),
    ((0,1,1,1,0), "III", "Em",   "C",    "3 fingers"),
    ((0,1,1,1,1), "IV",  "F",    "Dm",   "4 fingers"),
    ((1,1,1,1,1), "V",   "G",    "Em",   "5 fingers"),
    ((1,0,0,0,1), "VI",  "Am",   "F",    "thumb + pinky"),
    ((0,1,0,0,1), "VII", "Bdim", "G",    "index + pinky"),
]
RIGHT = [
    ((0,0,0,0,0), "Silence",       "fist"),
    ((0,1,0,0,0), "Triad",         "1 finger"),
    ((0,1,1,0,0), "1st inversion", "2 fingers"),
    ((0,1,1,1,0), "7th chord",     "3 fingers"),
    ((0,1,1,1,1), "9th chord",     "4 fingers"),
    ((1,1,0,0,0), "Bass note",     "add the thumb"),
]
left_cards  = "".join(f'<div class="g">{hand(*r[0], "L")}<b>{r[1]}</b><span>{r[4]}</span><em>{r[2]} / {r[3]}</em></div>' for r in LEFT)
right_cards = "".join(f'<div class="g">{hand(*r[0], "R")}<b>{r[1]}</b><span>{r[2]}</span></div>' for r in RIGHT)

# ------------------------------------------------------------------ shared look
CSS = """
:root{--bg:#070b2e;--bg-d:#0a1040;--surface:#10175a;--surface-2:#1a2374;--inset:#060926;
  --line:#8ea4ff;--line-dim:#5566c4;--line-faint:#2c3680;--text:#f3f5ff;--text-dim:#aab6ee;
  --accent:#ff4fb8;--accent-2:#ff9bd6;--accent-ink:#1c0618;--accent-sh:#b81f84;--func:#b4f23d;--warn:#ffe066;
  --hl:#ff4fb8;--hr:#b4f23d;--ho:#3a4699;--hp:#27328a;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
*{box-sizing:border-box}
html{background:var(--bg);scrollbar-color:var(--line-dim) var(--bg-d);scroll-behavior:smooth}
::selection{background:var(--accent);color:var(--accent-ink)}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--bg);color:var(--text);font:17px/1.55 var(--sans)}
a{color:var(--accent-2);text-underline-offset:3px}
a:focus-visible,summary:focus-visible{outline:2px solid var(--func);outline-offset:2px}
.bar{background:var(--bg-d);border-bottom:1px solid var(--line-faint)}
.bar div{max-width:1080px;margin:0 auto;padding:13px 24px;display:flex;justify-content:space-between;align-items:center;gap:16px}
.mark{font:700 19px var(--mono);letter-spacing:.5px;color:var(--text);text-decoration:none}
.mark i{font-style:normal;color:var(--accent)}
.bar nav{display:flex;flex-wrap:wrap;gap:6px 20px;font:14px var(--mono)}
@media (max-width:560px){.bar div{flex-direction:column;align-items:flex-start;gap:8px} .bar nav{gap:6px 16px}}
.bar nav a{color:var(--text-dim);text-decoration:none;padding-bottom:2px}
.bar nav a:hover,.bar nav a.here{color:var(--text);border-bottom:2px solid var(--accent)}
main{max-width:1080px;margin:0 auto;padding:0 24px 80px}
h1,h2,h3{font-family:var(--mono);font-weight:700;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,5.2vw,46px);letter-spacing:.6px;line-height:1.1}
h2{font-size:21px;color:var(--accent-2);margin:64px 0 18px}
h3{font-size:15px;margin-bottom:6px}
p{margin:0 0 14px}
.dim{color:var(--text-dim)}
.small{font-size:14px;color:var(--text-dim)}
.btn{display:inline-block;font:700 15px var(--mono);padding:11px 18px;text-decoration:none;color:var(--text);
  background:var(--surface-2);border:2px solid var(--line-dim)}
.btn:hover{border-color:var(--line)}
.btn.go{background:var(--accent);border-color:var(--accent);color:var(--accent-ink);box-shadow:4px 4px 0 var(--accent-sh)}
.btn.go:hover{transform:translate(1px,1px);box-shadow:3px 3px 0 var(--accent-sh)}
.btn:focus-visible{outline:2px solid var(--func);outline-offset:3px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 22px;padding:0;list-style:none}
.chips li{font:13px var(--mono);color:var(--func);border:1px solid var(--func);padding:2px 8px}
.hand{display:block;margin:0 auto}
.hl{fill:var(--hl)}.hr{fill:var(--hr)}.ho{fill:var(--ho)}.hp{fill:var(--hp)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:10px}
.g{background:var(--surface);border:1px solid var(--line-faint);padding:14px 6px 10px;text-align:center}
.g b{display:block;font:700 15px var(--mono);margin-top:6px}
.g span,.g em{display:block;font-size:13px;font-style:normal;color:var(--text-dim)}
.g em{font-family:var(--mono);font-size:12px;color:var(--accent-2);margin-top:2px}
.frame{border:1px solid var(--line-dim);background:var(--inset);box-shadow:8px 8px 0 var(--surface)}
.frame .t{font:12px var(--mono);color:var(--text-dim);background:var(--surface);border-bottom:1px solid var(--line-dim);padding:5px 9px;display:flex;justify-content:space-between}
.frame img,.frame iframe{display:block;width:100%;border:0}
figure{margin:18px 0 6px}
figcaption{font-size:14px;color:var(--text-dim);margin-top:14px}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:9px 12px;border:1px solid var(--line-faint)}
th{font:700 13px var(--mono);color:var(--text-dim);background:var(--bg-d)}
td:first-child{font-family:var(--mono);font-size:14px;color:var(--text);white-space:nowrap}
td{color:#dfe4ff}
footer{border-top:1px solid var(--line-faint);margin-top:72px;padding-top:20px;font-size:14px;color:var(--text-dim)}
"""

BAR = lambda here: f"""<header class="bar"><div>
<a class="mark" href="./">LOWK <i>hands</i></a>
<nav><a href="{DOWNLOAD_URL}">Download</a><a href="tutorial.html"{' class="here"' if here == 'tutorial' else ''}>Tutorial</a><a href="songs.html"{' class="here"' if here == 'songs' else ''}>Songbook</a><a href="{REPO}">GitHub</a></nav>
</div></header>"""

FOOT = f"""<footer>Free for non-commercial use under the PolyForm Noncommercial 1.0.0 license. Hand tracking by MediaPipe runs on your computer, and the camera picture is not uploaded. Source and issues on <a href="{REPO}">GitHub</a>. A <a href="https://lowk.cc">LOWK</a> project.</footer>"""

# ------------------------------------------------------------------ landing page
# Structure comes from the product: the device's picture is split by a dashed line into a chord
# half and a play half, and the page keeps that line going. Left of it is the left hand's
# material (pink), right of it the right hand's (lime). The opening is the instrument itself.
SPEC = [
    ("Output", "MIDI notes on the track, like a keyboard would send. Put any instrument after the device and route it anywhere in Live."),
    ("Chords", "The seven chords of the key and scale you choose, with a tilt of the left hand to borrow the major or minor version."),
    ("Voicings", "Triad, first inversion, seventh or ninth, each with an optional bass note an octave down."),
    ("Loudness", "The height of a hand sets velocity. Pick the right hand, the left, or a fixed level. CC 11 and CC 74 can be sent as well."),
    ("Views", "The camera picture with your hands outlined, inside the device or in a window that stays on top of Live."),
    ("Response", "A shape has to hold for 80 ms before it plays, so chords land about a tenth of a second after your hand. Good for pads and slow changes, not for tight rhythm."),
    ("Source", "One web page and a small Max patch, free for non-commercial use. Read it and build your own gestures on it."),
]
spec_rows = "".join(f"<div><dt>{t}</dt><dd>{d}</dd></div>" for t, d in SPEC)

SITE = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hand Chords: play chords in Ableton Live with your hands</title>
<meta name="description" content="A free Max for Live device that turns hand gestures in front of your camera into MIDI chords for any instrument in Ableton Live. Try it in the browser.">
<style>{CSS}
.open{{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:40px;align-items:end;padding:44px 0 26px}}
.open p{{font-size:19px;color:#dfe4ff;max-width:34em;margin:12px 0 0}}
.act{{display:flex;flex-direction:column;align-items:flex-end;gap:10px;text-align:right}}
.act .row{{display:flex;flex-wrap:wrap;gap:12px;justify-content:flex-end}}
.stage{{position:relative}}
.stage .frame{{max-width:720px;margin:0 auto;position:relative;z-index:1}}
.stage iframe{{aspect-ratio:480/394;background:var(--inset)}}
.stage .cap{{max-width:720px;margin:14px auto 0;font-size:14px;color:var(--text-dim);display:flex;justify-content:space-between;gap:20px}}
.halves{{display:grid;grid-template-columns:1fr 1fr;margin-top:8px}}
.half{{padding:34px 0 10px}}
.half.l{{padding-right:36px}} .half.r{{padding-left:36px;border-left:1px dashed var(--line-dim)}}
.half h2{{margin:0 0 8px}} .half.r h2{{color:var(--func)}}
.half p{{max-width:32em}}
.half .grid{{grid-template-columns:repeat(auto-fill,minmax(94px,1fr));gap:8px;margin:16px 0 12px}}
.half.l .g{{border-color:#5a2c78}} .half.r .g{{border-color:#3f5a3a}}
.half.r .g em{{color:var(--func)}}
.rule{{border:0;border-top:1px dashed var(--line-dim);margin:0}}
dl.spec{{margin:0;border-top:1px solid var(--line-faint)}}
dl.spec div{{display:grid;grid-template-columns:150px minmax(0,1fr);gap:24px;padding:13px 0;border-bottom:1px solid var(--line-faint)}}
dl.spec dt{{font:700 14px var(--mono);color:var(--text)}}
dl.spec dd{{margin:0;color:#dfe4ff;max-width:62ch}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:40px}}
ol.steps{{margin:0;padding-left:22px}} ol.steps li{{margin-bottom:8px;max-width:34em}}
@media (max-width:820px){{
  .open{{grid-template-columns:1fr;gap:20px;padding-top:30px}} .act{{align-items:flex-start;text-align:left}} .act .row{{justify-content:flex-start}}
  .halves,.two{{grid-template-columns:1fr}} .half.l{{padding-right:0}} .half.r{{padding-left:0;border-left:0;border-top:1px dashed var(--line-dim)}}
  .stage .cap{{flex-direction:column;gap:4px}} dl.spec div{{grid-template-columns:1fr;gap:2px}} .bar nav{{gap:14px}}
}}
</style></head><body>
{BAR('home')}
<main>
<section class="open">
<div>
<h1>Hand Chords</h1>
<p>Play chords in Ableton Live by holding up fingers in front of your camera. The left hand picks the chord and the right hand plays it.</p>
</div>
<div class="act">
<div class="row"><a class="btn go" href="{DOWNLOAD_URL}">Download Hand Chords</a><a class="btn" href="tutorial.html">Read the tutorial</a></div>
<span class="small">Free Max for Live device for macOS and Windows.</span>
</div>
</section>

<section class="stage" aria-label="Try Hand Chords">
<div class="frame">
<div class="t"><span>Hand Chords</span><span>running in your browser</span></div>
<iframe src="demo.html?demo" allow="camera" title="Hand Chords running in the browser. Drawn hands play C, G, A minor and F. Press Use my camera to play it yourself."></iframe>
</div>
<p class="cap"><span>Drawn hands are playing C, G, Am, F. Press <b>Sound on</b> to hear them, and pick a sound next to it.</span><span>Press <b>Use my camera</b> to play it yourself. The picture stays on your computer.</span></p>

<div class="halves">
<div class="half l">
<h2>Left hand picks the chord</h2>
<p>Hold up one to five fingers for chords I to V of your key. Two more shapes reach VI and VII. Make a fist and the chord stays chosen.</p>
<div class="grid">{left_cards}</div>
<p class="small">Names shown for C major / A minor. Tilt the hand to swap major and minor.</p>
</div>
<div class="half r">
<h2>Right hand plays it</h2>
<p>Open fingers to sound the chord and choose its voicing. Close the hand for silence. Raise it to play louder.</p>
<div class="grid">{right_cards}</div>
<p class="small">Height sets velocity. Tilt can send brightness to instruments that listen for it.</p>
</div>
</div>
<hr class="rule">
</section>

<h2>What it does</h2>
<dl class="spec">{spec_rows}</dl>

<div class="two">
<div>
<h2>Install</h2>
<ol class="steps">
<li>Download and unzip. Move the <b>HandChords</b> folder into your Ableton User Library.</li>
<li>Drag <b>Hand Chords</b> onto a MIDI track and put an instrument after it.</li>
<li>Press <b>Start</b>, or <b>Float</b> for a window that stays on top, and allow the camera.</li>
</ol>
<p class="dim" style="margin-top:12px">The <a href="tutorial.html">tutorial</a> has every gesture, a first exercise and fixes for common problems. The <a href="songs.html">songbook</a> has ten songs written out for both hands, each in a simple and a fuller version. PDF copies of both are in the download.</p>
</div>
<div>
<h2>You need</h2>
<table>
<tr><td>Ableton Live</td><td>Live 11 or 12: Suite, or Standard with Max for Live.</td></tr>
<tr><td>System</td><td>macOS or Windows.</td></tr>
<tr><td>Camera</td><td>Any webcam. A built-in laptop camera is fine.</td></tr>
<tr><td>Internet</td><td>The hand-tracking files come with the download. If the device can't read them, it loads them online instead.</td></tr>
</table>
</div>
</div>
{FOOT}
</main></body></html>"""

# ------------------------------------------------------------------ tutorial (screen: LOWK dark, print: light)
def tutorial(img):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hand Chords tutorial</title>
<style>{CSS}
main.doc{{max-width:1080px;display:grid;grid-template-columns:200px minmax(0,1fr);gap:56px;align-items:start}}
.rail{{position:sticky;top:20px;padding-top:52px;font:13px/1.35 var(--mono)}}
.rail b{{display:block;color:var(--text-dim);font-weight:400;margin-bottom:10px}}
.rail a{{display:block;color:var(--text-dim);text-decoration:none;padding:5px 0 5px 12px;border-left:1px solid var(--line-faint)}}
.rail a:hover{{color:var(--text)}} .rail a.on{{color:var(--text);border-left-color:var(--accent)}}
.col{{min-width:0;max-width:720px}} .col>p,.col>ul,.col>ol{{max-width:68ch}}
h2.lh{{color:var(--accent-2)}} h2.rh{{color:var(--func)}}
@media (max-width:860px){{main.doc{{grid-template-columns:1fr;gap:0}} .rail{{position:static;padding-top:26px;columns:2}} .rail b{{column-span:all}}}}
.top{{padding:44px 0 6px}} .top p{{font-size:19px;color:#dfe4ff;margin-top:12px;max-width:34em}}
h2{{margin:52px 0 14px;padding-top:18px;border-top:1px solid var(--line-faint)}}
h2 small{{font:400 13px var(--mono);color:var(--text-dim);margin-left:8px}}
ol,ul{{margin:0 0 14px;padding-left:22px}} li{{margin-bottom:6px}}
.split{{display:grid;grid-template-columns:1fr 1fr;border:1px solid var(--line-dim);background:var(--surface);margin:14px 0}}
.split div{{padding:14px 16px}} .split div+div{{border-left:1px dashed var(--line-dim)}}
.split b{{display:block;font:700 13px var(--mono);margin-bottom:3px}}
.split .l b{{color:var(--accent-2)}} .split .r b{{color:var(--func)}}
.note{{border:1px solid var(--warn);padding:12px 16px;margin:16px 0;color:#f3f5ff;background:var(--bg-d);max-width:68ch}}
.note b{{font-family:var(--mono);color:var(--warn)}}
.ex{{grid-template-columns:repeat(4,minmax(0,1fr));max-width:520px}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:28px}}
.shots{{display:grid;grid-template-columns:1.25fr 1fr;gap:26px;align-items:start}}
@media (max-width:720px){{.cols,.shots{{grid-template-columns:1fr}}}}
@page{{size:A4;margin:13mm 15mm 12mm}}
@media print{{
  :root{{--bg:#fff;--bg-d:#f1f2fa;--surface:#f6f7fd;--surface-2:#eceefb;--inset:#060926;--line:#1a2374;--line-dim:#7d8bd6;--line-faint:#c9cff0;
    --text:#0d1140;--text-dim:#4a5296;--accent:#d11a8a;--accent-2:#c0177e;--func:#3f7a00;--warn:#a87400;--hl:#e0349c;--hr:#6fae00;--ho:#c5cae6;--hp:#dfe2f3}}
  html,body{{background:#fff}} body{{font:10pt/1.42 "Liberation Sans",Arial,Helvetica,sans-serif}}
  .bar,.rail{{display:none}} main.doc{{display:block;max-width:none;padding:0}} .col,.col>p,.col>ul,.col>ol,.note{{max-width:none}} h2.rh{{color:var(--func)}}
  .top{{padding:0 0 2pt}} .top p{{font-size:11pt;color:var(--text-dim);margin-top:4pt}}
  h1{{font-size:24pt}} h2{{font-size:12.5pt;margin:13pt 0 6pt;padding-top:7pt;border-top:1.2pt solid var(--text);break-after:avoid}}
  p,td,li{{color:var(--text)}} td{{color:var(--text)}} .note{{color:var(--text)}}
  p{{margin-bottom:6pt}} ol,ul{{margin-bottom:6pt;padding-left:15pt}} li{{margin-bottom:2pt}}
  table{{font-size:9.3pt}} th,td{{padding:3.5pt 6pt}} td:first-child{{font-size:8.8pt}} th{{font-size:8pt}}
  .grid{{grid-template-columns:repeat(7,minmax(0,1fr));gap:5pt}} .grid.r6{{grid-template-columns:repeat(6,minmax(0,1fr))}} .grid.ex{{grid-template-columns:repeat(4,minmax(0,1fr));max-width:300pt}}
  .g{{padding:6pt 2pt 5pt;break-inside:avoid}} .g b{{font-size:10pt;margin-top:2pt}} .g span{{font-size:8pt}} .g em{{font-size:7.6pt}}
  .hand{{width:44px;height:53px}}
  .split div{{padding:6pt 8pt;font-size:9.3pt}} .split b{{font-size:8.5pt}}
  .note{{padding:6pt 9pt;margin:7pt 0;font-size:9.3pt;break-inside:avoid}}
  .frame{{box-shadow:none}} .frame .t{{font-size:7.5pt;padding:2pt 5pt}}
  figure{{margin:6pt 0 2pt;break-inside:avoid}} figcaption{{font-size:8.5pt;margin-top:4pt}}
  .shots{{gap:14pt}} .cols{{gap:16pt}} tr{{break-inside:avoid}}
  footer{{margin-top:12pt;padding-top:6pt;font-size:8pt}}
  .pb{{break-before:page}}
}}
</style></head><body>
{BAR('tutorial')}
<main class="doc">
<nav class="rail" aria-label="Contents"><b>On this page</b>
<a href="#s1">1. Set up</a><a href="#s2">2. The two views</a><a href="#s3">3. Left hand</a><a href="#s4">4. Right hand</a><a href="#s5">5. First exercise</a><a href="#s6">6. Controls</a><a href="#s7">7. Tracking well</a><a href="#s8">8. Fixes</a>
</nav>
<div class="col">
<div class="top"><h1>Hand Chords tutorial</h1>
<p>Everything you need to play chords in Ableton Live with your hands: setup, every gesture, a first exercise and fixes.</p></div>

<h2 id="s1">1. Set up</h2>
<ol>
<li>Unzip the download and move the <b>HandChords</b> folder into your Ableton <b>User Library</b>. Keep its files together.</li>
<li>In Live, drag <b>Hand Chords</b> from the User Library onto a MIDI track and put any instrument after it on the same track.</li>
<li>Press <b>Start</b> to see the camera inside the device, or <b>Float</b> for a larger window that stays on top of Live. Allow camera access for Ableton Live if your system asks.</li>
<li>Choose <b>Key</b> and <b>Scale</b>. Arm the track if you want to record the chords.</li>
</ol>
<p>You need Live Suite, or Standard with Max for Live, and a webcam. The hand-tracking files come with the download. If the device can't read them, it loads them from the internet instead.</p>

<h2 id="s2">2. The two views</h2>
<div class="shots">
<figure><div class="frame"><div class="t"><span>Hand Chords, in the device</span><span>Start</span></div><img src="{img}device.png" alt="The device view: the camera picture on the left with both hands outlined, the chord name G, its numeral V and its notes on the right, and the settings below."></div>
<figcaption><b>Start</b> shows the picture in the device. The chord, its numeral and its notes are beside it, with the settings underneath.</figcaption></figure>
<figure><div class="frame"><div class="t"><span>Hand Chords</span><span>Float</span></div><img src="{img}float.png" alt="The floating window: a larger picture with the chord name A minor 7 written in the bottom left corner and the settings in a bar below."></div>
<figcaption><b>Float</b> moves it to a window that stays on top of Live, with the chord written on the picture. Press Start to bring it back.</figcaption></figure>
</div>
<p class="small">These pictures use drawn hands. In Live you see your camera, mirrored.</p>
<div class="split"><div class="l"><b>Left half: chord</b>Your left hand chooses which chord of the key.</div><div class="r"><b>Right half: play</b>Your right hand plays it and shapes it.</div></div>
<p>The dashed line down the middle decides a hand's job, so keep each hand on its side. White squares on the fingertips mark the fingers the device counts as raised. If one is missing, straighten that finger or turn your palm towards the camera.</p>

<h2 id="s3" class="pb lh">3. Left hand: which chord <small>examples in C major / A minor</small></h2>
<div class="grid">{left_cards}</div>
<ul style="margin-top:12px">
<li><b>The chord stays chosen</b> when you make a fist or take the left hand away, so you can rest it.</li>
<li><b>Tilt the hand</b> more than about 30° to either side to swap major and minor: C becomes Cm, Dm becomes D.</li>
</ul>

<h2 id="s4" class="rh">4. Right hand: play and shape</h2>
<div class="grid r6">{right_cards}</div>
<table style="margin-top:14px">
<tr><th>Movement</th><th>What it does</th><th>MIDI</th></tr>
<tr><td>Raise or lower</td><td>Louder or softer: sets how hard the next chord is struck. The green bar at the edge of the picture shows the level. Under <b>Loud</b> you can give this job to the left hand, or switch it off.</td><td>Velocity</td></tr>
<tr><td>Tilt left or right</td><td>Brightness, if <b>CC</b> is ticked and your instrument listens to it.</td><td>CC 74</td></tr>
<tr><td>Leave the picture</td><td>The chord stops after a quarter of a second.</td><td>Note off</td></tr>
</table>
<div class="note"><b>What is CC?</b> Besides notes, MIDI can carry numbered control messages (control change, CC) that move a setting while a note is held. With <b>CC</b> ticked the device also sends CC 11, expression, so a held chord gets louder and softer as the hand moves, and CC 74, brightness, from the right hand's tilt. An instrument only reacts if it listens to those numbers. Notes and velocity work everywhere, so untick CC if nothing changes or the extra data gets in the way.</div>

<h2 id="s5">5. First exercise: C, G, Am, F</h2>
<p>Set Key to C and Scale to Major. Hold one finger up on the right hand the whole time and change only the left hand, one bar each:</p>
<div class="grid ex">
<div class="g">{hand(0,1,0,0,0,"L")}<b>C</b><span>1 finger</span></div>
<div class="g">{hand(1,1,1,1,1,"L")}<b>G</b><span>5 fingers</span></div>
<div class="g">{hand(1,0,0,0,1,"L")}<b>Am</b><span>thumb + pinky</span></div>
<div class="g">{hand(0,1,1,1,1,"L")}<b>F</b><span>4 fingers</span></div>
</div>
<p style="margin-top:12px">When that feels steady, open three fingers on the right hand for seventh chords, and close it into a fist between chords to leave gaps. The <a href="songs.html">songbook</a> has ten songs written out the same way.</p>

<div class="cols pb">
<div>
<h2 id="s6">6. Controls</h2>
<table>
<tr><td>Start</td><td>Camera and tracking inside the device. Also brings the picture back from the floating window.</td></tr>
<tr><td>Float</td><td>Moves the picture to a larger window that stays on top of Live.</td></tr>
<tr><td>Stop</td><td>Camera off. Releases any sounding notes.</td></tr>
<tr><td>Help</td><td>Opens this tutorial.</td></tr>
<tr><td>Key, Scale</td><td>The key the seven chords are built from.</td></tr>
<tr><td>Oct</td><td>Moves everything an octave down or up.</td></tr>
<tr><td>Loud</td><td>Which hand's height sets loudness: right, left, or fixed.</td></tr>
<tr><td>CC</td><td>Also sends CC 11 and CC 74. See section 4.</td></tr>
<tr><td>Camera</td><td>Chooses the camera. It is remembered, and a phone camera is skipped unless you pick it.</td></tr>
</table>
</div>
<div>
<h2 id="s7">7. Getting it to track well</h2>
<ul>
<li>Light your hands from the front. A bright window behind you makes tracking unsteady.</li>
<li>Sit so both hands fit in the picture with your palms facing the camera.</li>
<li>A gesture has to hold for a moment (80 ms) before it plays, so make shapes clearly and don't rush between them.</li>
<li>Thumb detection is the least reliable. Make thumb gestures wide.</li>
<li>The picture shows frames per second. Below about 20 the response feels slow: close other apps that use the camera.</li>
</ul>
</div>
</div>

<h2 id="s8">8. If something goes wrong</h2>
<table>
<tr><th>What you see</th><th>What to try</th></tr>
<tr><td>Nothing after Start<br>or Float</td><td>Press Stop, wait a second, and try again. Make sure <i>handchords.html</i> is in the same folder as the device.</td></tr>
<tr><td>"Camera blocked"</td><td>Allow the camera for Ableton Live in your system privacy settings, then press Stop and Start.</td></tr>
<tr><td>"Tracking failed<br>to load"</td><td>Check the internet connection, then press Stop and Start.</td></tr>
<tr><td>Wrong camera</td><td>Pick the right one under Camera once. It is remembered from then on.</td></tr>
<tr><td>Picture, no sound</td><td>Put an instrument after the device, show the left hand once to choose a chord, and open at least one finger on the right hand.</td></tr>
<tr><td>Wrong chord<br>now and then</td><td>Watch the white fingertip squares to see what the device thinks your hand is doing.</td></tr>
<tr><td>Live closes when<br>the camera opens</td><td>Seen once, on Live 11.3 running through Rosetta on an Apple silicon Mac, in an early build. Save your set before the first Start. If it happens, quit Live, select it in Finder, choose Get Info, untick <i>Open using Rosetta</i>, and try again.</td></tr>
</table>
{FOOT}
</div>
</main>
<script>
(function(){{
  var links = [].slice.call(document.querySelectorAll('.rail a'));
  if (!('IntersectionObserver' in window) || !links.length) return;
  var io = new IntersectionObserver(function(es){{
    es.forEach(function(e){{ if (e.isIntersecting) links.forEach(function(a){{ a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id); }}); }});
  }}, {{ rootMargin: '-10% 0px -75% 0px' }});
  links.forEach(function(a){{ var t = document.querySelector(a.getAttribute('href')); if (t) io.observe(t); }});
}})();
</script>
</body></html>"""

# ------------------------------------------------------------------ songbook
NOTE = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
SCALES = {"Major": [0,2,4,5,7,9,11], "Minor": [0,2,3,5,7,8,10]}
ROMAN = ['I','II','III','IV','V','VI','VII']
def chord(key, scale, deg, voicing=1):
    """Name and numeral of scale degree deg (1-7) in a voicing (1 triad, 2 first inversion,
    3 seventh, 4 ninth), spelled with sharps exactly like the device does."""
    sc = SCALES[scale]; k = NOTE.index(key); d = deg - 1
    sp = lambda i: sc[i % 7] + 12 * (i // 7)
    r, t, f, sv = sp(d), sp(d + 2), sp(d + 4), sp(d + 6)
    third, fifth, sev = t - r, f - r, sv - r
    dim = (third, fifth) == (3, 6)
    root = NOTE[(k + r) % 12]
    if voicing <= 2:
        name = root + ("dim" if dim else ("m" if third == 3 else ""))
        if voicing == 2: name += "/" + NOTE[(k + t) % 12]
    else:
        nine = voicing == 4
        if dim: suf = "m7b5"
        elif third == 4: suf = ("maj9" if nine else "maj7") if sev == 11 else ("9" if nine else "7")
        else: suf = ("m9" if nine else "m7") if sev == 10 else "m(maj7)"
        name = root + suf
    rn = ROMAN[d].lower() if third == 3 else ROMAN[d]
    return name, rn + ("°" if dim else "")

RH = {1: (0,1,0,0,0), 2: (0,1,1,0,0), 3: (0,1,1,1,0), 4: (0,1,1,1,1)}
RH_TEXT = {1: "1 finger", 2: "2 fingers", 3: "3 fingers", 4: "4 fingers"}

# Main chord loops only, simplified to the device's seven chords. One entry per bar.
# Simple: the left-hand degree, right hand holds one finger.
# Fuller: (degree, right-hand voicing, bass note with the thumb) per bar. These are arrangements
# for this instrument, not transcriptions.
SONGS = [
    ("Let It Be", "The Beatles", "C", "Major", "", "Verse and chorus",
     [1,5,6,4, 1,5,4,1],
     [(1,1,1),(5,1,0),(6,3,0),(4,3,0), (1,1,1),(5,1,0),(4,2,0),(1,1,0)],
     "A bass note under the first chord of each line, sevenths on Am and F, and F turned over so the last line walks down."),
    ("Stand by Me", "Ben E. King", "A", "Major", "", "All the way through",
     [1,1,6,6, 4,5,1,1],
     [(1,1,1),(1,1,0),(6,3,0),(6,3,0), (4,3,0),(5,3,0),(1,1,1),(1,1,0)],
     "Sevenths on F#m, D and E. The thumb adds a low A where the bass line lands."),
    ("No Woman, No Cry", "Bob Marley and the Wailers", "C", "Major", "", "Chorus",
     [1,5,6,4],
     [(1,1,1),(5,2,0),(6,3,0),(4,3,0)],
     "G turned over to G/B so the bass steps down from C to A, then sevenths on Am and F."),
    ("With or Without You", "U2", "D", "Major", "", "All the way through",
     [1,5,6,4],
     [(1,1,1),(5,2,0),(6,3,0),(4,3,0)],
     "The same idea a tone higher: a low D, A/C# as the stepping stone, then Bm7 and Gmaj7."),
    ("Zombie", "The Cranberries", "E", "Minor", "", "All the way through",
     [1,6,3,7],
     [(1,1,1),(6,3,0),(3,1,0),(7,2,0)],
     "A low E under the first chord, a seventh on C, and D turned over to D/F#."),
    ("Perfect", "Ed Sheeran", "G#", "Major", "The song is in A flat, which the device calls G#.", "Verse",
     [1,6,4,5],
     [(1,1,1),(6,3,0),(4,3,0),(5,3,0)],
     "Sevenths on every chord after the first, ending on D#7 to pull back to the start."),
    ("Riptide", "Vance Joy", "C#", "Major", "The song is in D flat, which the device calls C#.", "Verse and chorus",
     [6,5,1,1],
     [(6,3,0),(5,1,0),(1,1,1),(1,3,0)],
     "A seventh on the minor chord, a low C# when the loop comes home, then C#maj7 for the last bar."),
    ("Knockin' on Heaven's Door", "Bob Dylan", "G", "Major", "", "All the way through",
     [1,5,2,2, 1,5,4,4],
     [(1,1,1),(5,1,0),(2,3,0),(2,3,0), (1,1,1),(5,1,0),(4,3,0),(4,1,0)],
     "A low G at the start of each line, Am7 in the first line and Cmaj7 falling to plain C in the second."),
    ("Don't Stop Believin'", "Journey", "E", "Major", "", "Verse",
     [1,5,6,4, 1,5,3,4],
     [(1,1,1),(5,1,0),(6,3,0),(4,1,0), (1,1,1),(5,1,0),(3,3,0),(4,3,0)],
     "A low E at the start of each line and sevenths on the minor chords. The last A becomes Amaj7."),
    ("Counting Stars", "OneRepublic", "C#", "Minor", "", "Verse and chorus",
     [1,3,7,6],
     [(1,3,0),(3,1,0),(7,1,0),(6,3,0)],
     "Sevenths on the first and last chord of the loop."),
]
def bar(key, scale, d, v, bass):
    name, rn = chord(key, scale, d, v)
    rh = (bass,) + RH[v][1:]
    return (f'<div class="g"><div class="hh">{use("L%d" % d, 40)}{use("R%d%d" % (v, bass), 40)}</div><b>{name}</b>'
            f'<span class="lt">{LEFT[d-1][4]}</span><span class="rt">{RH_TEXT[v]}{" + thumb" if bass else ""}</span><em>{rn}</em></div>')

def song_html(n, title, artist, key, scale, note, part, simple, fuller, what):
    out = [f'<section class="song" id="song{n}"><h2>{title}</h2><p class="by">{artist}. {part}.</p>',
           f'<ul class="chips"><li>Key {key}</li><li>Scale {scale}</li></ul>']
    if note: out.append(f'<p class="small">{note}</p>')
    out.append('<h3>Simple</h3><div class="grid bars">' + "".join(bar(key, scale, d, 1, 0) for d in simple) + '</div>')
    out.append(f'<h3>Fuller</h3><p class="what">{what}</p><div class="grid bars">' + "".join(bar(key, scale, *x) for x in fuller) + '</div>')
    out.append('</section>')
    return "".join(out)

def songbook(print_mode):
    defs = "".join(f'<symbol id="L{d}" viewBox="0 0 60 72">{hand(*LEFT[d-1][0], "L", None)}</symbol>' for d in range(1, 8))
    defs += "".join(f'<symbol id="R{v}{b}" viewBox="0 0 60 72">{hand(b, *RH[v][1:], "R", None)}</symbol>' for v in RH for b in (0, 1))
    defs = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{defs}</defs></svg>'
    songs = "".join(song_html(i + 1, *sg) for i, sg in enumerate(SONGS))
    rail = "".join(f'<a href="#song{i+1}">{sg[0]}</a>' for i, sg in enumerate(SONGS))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hand Chords songbook</title>
<meta name="description" content="Ten well-known songs written out as two-hand shapes for Hand Chords, in a simple and a fuller version, with the key and scale to set.">
<style>{CSS}
main.doc{{max-width:1080px;display:grid;grid-template-columns:200px minmax(0,1fr);gap:56px;align-items:start}}
.rail{{position:sticky;top:20px;padding-top:52px;font:13px/1.35 var(--mono)}}
.rail b{{display:block;color:var(--text-dim);font-weight:400;margin-bottom:10px}}
.rail a{{display:block;color:var(--text-dim);text-decoration:none;padding:5px 0 5px 12px;border-left:1px solid var(--line-faint)}}
.rail a:hover{{color:var(--text)}}
.col{{min-width:0;max-width:760px}}
.top{{padding:44px 0 6px}} .top p{{font-size:19px;color:#dfe4ff;margin-top:12px;max-width:34em}}
.how{{border:1px solid var(--line-dim);background:var(--surface);padding:14px 18px;margin:22px 0 0;max-width:68ch}}
.how ol{{margin:0;padding-left:20px}} .how li{{margin-bottom:4px}}
.song{{margin-top:44px;padding-top:20px;border-top:1px solid var(--line-faint);break-inside:avoid}}
.song h2{{margin:0;color:var(--text)}} .song .by{{color:var(--text-dim);margin:2px 0 12px}}
.song h3{{color:var(--text);font-size:14px;margin:18px 0 8px}}
.song .what{{color:var(--text-dim);font-size:15px;max-width:60ch;margin:0 0 10px}}
.hh{{display:flex;justify-content:center;gap:2px}} .hh .hand{{margin:0}}
.g .lt{{color:var(--accent-2)}} .g .rt{{color:var(--func)}}
.key{{display:flex;flex-wrap:wrap;gap:8px 22px;margin:14px 0 0;font-size:15px}} .key b{{font-family:var(--mono)}} .key .l b{{color:var(--accent-2)}} .key .r b{{color:var(--func)}}
.song .chips{{margin-bottom:8px}}
.bars{{grid-template-columns:repeat(4,minmax(0,1fr));max-width:600px}}
@media (max-width:860px){{main.doc{{grid-template-columns:1fr;gap:0}} .rail{{position:static;padding-top:26px;columns:2}} .rail b{{column-span:all}}}}
@page{{size:A4;margin:13mm 15mm 12mm}}
@media print{{
  :root{{--bg:#fff;--bg-d:#f1f2fa;--surface:#f6f7fd;--surface-2:#eceefb;--line:#1a2374;--line-dim:#7d8bd6;--line-faint:#c9cff0;
    --text:#0d1140;--text-dim:#4a5296;--accent:#d11a8a;--accent-2:#c0177e;--func:#3f7a00;--hl:#e0349c;--hr:#6fae00;--ho:#c5cae6;--hp:#dfe2f3}}
  html,body{{background:#fff}} body{{font:10pt/1.4 "Liberation Sans",Arial,Helvetica,sans-serif}}
  .bar,.rail{{display:none}} main.doc{{display:block;max-width:none;padding:0}} .col{{max-width:none}}
  .top{{padding:0}} .top p{{font-size:11pt;color:var(--text-dim);margin-top:4pt}} h1{{font-size:24pt}}
  .how{{padding:6pt 10pt;margin-top:8pt;font-size:9.5pt;max-width:none}} .how li,p,li{{color:var(--text)}}
  .song{{margin-top:11pt;padding-top:8pt;border-top:1.2pt solid var(--text)}} .song h2{{font-size:13pt}} .song .by{{margin:1pt 0 5pt;font-size:9.5pt}}
  .song h3{{font-size:9pt;margin:6pt 0 3pt}} .song .what{{font-size:8.8pt;margin:0 0 4pt;max-width:none}} .key{{font-size:9.5pt;margin-top:6pt}} .chips{{margin-bottom:3pt}} .chips li{{font-size:8.5pt;padding:1pt 5pt}}
  .bars{{max-width:380pt;gap:4pt}} .g{{padding:5pt 2pt 4pt}} .g b{{font-size:10pt;margin-top:1pt}} .g span{{font-size:7.6pt}} .g em{{font-size:7.6pt}}
  .hand{{width:30px;height:36px}} .small{{font-size:8.5pt}}
  footer{{margin-top:12pt;padding-top:6pt;font-size:8pt}}
}}
</style></head><body>
{BAR('songs')}
{defs}
<main class="doc">
<nav class="rail" aria-label="Songs"><b>Songs</b>{rail}</nav>
<div class="col">
<div class="top"><h1>Hand Chords songbook</h1>
<p>Ten well-known songs written out as hand shapes, each in a simple and a fuller version. One card is one bar.</p></div>
<div class="how"><ol>
<li>Set <b>Key</b> and <b>Scale</b> in the device to the values shown for the song.</li>
<li>Start with <b>Simple</b>: the right hand keeps one finger up and only the left hand changes.</li>
<li>Move to <b>Fuller</b> when that is steady: now the right hand changes too, for sevenths, turned-over chords and bass notes.</li>
<li>Change shape just before each bar starts.</li>
</ol>
<div class="key"><span class="l"><b>Pink</b> is the left hand: which chord.</span><span class="r"><b>Green</b> is the right hand: how it is played.</span></div></div>
<p class="small" style="margin-top:12px;max-width:68ch">These are the main chord loops, simplified to the seven chords the device plays, without melody or words. The fuller versions are arrangements made for this instrument, not transcriptions of the records.</p>
{songs}
{FOOT}
</div></main></body></html>"""

os.makedirs(f"{ROOT}/site", exist_ok=True)
open(f"{ROOT}/site/index.html", "w").write(SITE)
open(f"{ROOT}/site/tutorial.html", "w").write(tutorial(IMG_WEB))
open(f"{ROOT}/docs/tutorial.print.html", "w").write(tutorial(IMG_PRINT))
open(f"{ROOT}/site/songs.html", "w").write(songbook(False))
open(f"{ROOT}/docs/songbook.print.html", "w").write(songbook(True))
shutil.copyfile(f"{ROOT}/device/handchords.html", f"{ROOT}/site/demo.html")
print("ok")
