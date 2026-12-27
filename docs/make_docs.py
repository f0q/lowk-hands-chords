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
    return (f'<svg class="hand" width="{size}" height="{size*72//60}" viewBox="0 0 60 72" aria-hidden="true">'
            f'<g{flip}>{"".join(parts)}</g></svg>')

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
html{background:var(--bg)}
body{margin:0;background:var(--bg);color:var(--text);font:17px/1.55 var(--sans)}
a{color:var(--accent-2)}
a:focus-visible,summary:focus-visible{outline:2px solid var(--func);outline-offset:2px}
.bar{background:var(--bg-d);border-bottom:1px solid var(--line-faint)}
.bar div{max-width:1080px;margin:0 auto;padding:13px 24px;display:flex;justify-content:space-between;align-items:center;gap:16px}
.mark{font:700 19px var(--mono);letter-spacing:.5px;color:var(--text);text-decoration:none}
.mark i{font-style:normal;color:var(--accent)}
.bar nav{display:flex;gap:20px;font:14px var(--mono)}
.bar nav a{color:var(--text-dim);text-decoration:none;padding-bottom:2px}
.bar nav a:hover,.bar nav a.here{color:var(--text);border-bottom:2px solid var(--accent)}
main{max-width:1080px;margin:0 auto;padding:0 24px 80px}
h1,h2,h3{font-family:var(--mono);font-weight:700;margin:0}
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
<nav><a href="{DOWNLOAD_URL}">Download</a><a href="tutorial.html"{' class="here"' if here == 'tutorial' else ''}>Tutorial</a><a href="{REPO}">GitHub</a></nav>
</div></header>"""

FOOT = f"""<footer>Free for non-commercial use under the PolyForm Noncommercial 1.0.0 license. Hand tracking by MediaPipe runs on your computer, and the camera picture is not uploaded. Source and issues on <a href="{REPO}">GitHub</a>. A <a href="https://lowk.cc">LOWK</a> project.</footer>"""

# ------------------------------------------------------------------ landing page
SITE = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hand Chords: play chords in Ableton Live with your hands</title>
<meta name="description" content="A free Max for Live device that turns hand gestures in front of your camera into MIDI chords for any instrument in Ableton Live.">
<style>{CSS}
.hero{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:44px;align-items:center;padding:56px 0 8px}}
.hero p.lead{{font-size:19px;color:#dfe4ff;max-width:30em;margin:14px 0 18px}}
.cta{{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:14px}}
.feat{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.feat div{{border:1px solid var(--line-faint);background:var(--surface);padding:16px 18px}}
.feat p{{margin:0;font-size:15px;color:#dfe4ff}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:28px}}
.two h2{{margin-top:64px}}
ol.steps{{margin:0;padding-left:22px}} ol.steps li{{margin-bottom:8px}}
@media (max-width:820px){{.hero,.two{{grid-template-columns:1fr}} .hero{{padding-top:34px;gap:30px}} .feat{{grid-template-columns:1fr}} .bar nav{{gap:14px}}}}
</style></head><body>
{BAR('home')}
<main>
<section class="hero">
<div>
<h1>Hand Chords</h1>
<p class="lead">Play chords in Ableton Live by holding up fingers in front of your camera. The left hand chooses the chord, the right hand plays it, and the MIDI goes to whatever instrument is next on the track.</p>
<ul class="chips"><li>Free, non-commercial</li><li>Max for Live</li><li>Tested on macOS, Live 11</li></ul>
<div class="cta"><a class="btn go" href="{DOWNLOAD_URL}">Download Hand Chords</a><a class="btn" href="tutorial.html">Read the tutorial</a></div>
<p class="small">Needs Live Suite, or Standard with Max for Live, a webcam, and an internet connection when you start the camera. The same file should run on Windows, but that is not tested yet.</p>
</div>
<figure class="frame" style="margin:0">
<div class="t"><span>Hand Chords</span><span>demo</span></div>
<iframe src="demo.html?demo" title="Hand Chords demo: two drawn hands play the chords C, G, A minor and F" style="aspect-ratio:480/394" loading="lazy"></iframe>
</figure>
</section>
<p class="small" style="text-align:right;margin-top:18px">The demo runs the real device with drawn hands. In Live you see your camera instead.</p>

<h2>What you get</h2>
<div class="feat">
<div><h3>Seven chords on one hand</h3><p>One to five fingers pick chords I to V of your key. Two more shapes give VI and VII. Tilt the hand to swap major and minor.</p></div>
<div><h3>Any instrument</h3><p>It is a MIDI effect. Put Wavetable, a sampler or a third-party synth after it and route it like any other MIDI in Live.</p></div>
<div><h3>Triads to ninths</h3><p>The right hand chooses how the chord is voiced: triad, first inversion, seventh or ninth, with an optional bass note.</p></div>
<div><h3>Loudness from height</h3><p>Raise a hand to play louder. Choose which hand does it, or switch it off. Optional CC 11 and CC 74 for expression and brightness.</p></div>
<div><h3>See what you play</h3><p>The camera view shows your hands, the chord name and its notes, inside the device or in a window that stays on top of Live.</p></div>
<div><h3>Open source</h3><p>One web page and a small Max patch. Read it, change it, and build your own gestures on top of it.</p></div>
</div>

<h2>Left hand: which chord</h2>
<div class="grid">{left_cards}</div>
<p class="small" style="margin-top:10px">Chord names are for C major / A minor. The device works in any key.</p>

<h2>Right hand: how it plays</h2>
<div class="grid">{right_cards}</div>

<div class="two">
<div>
<h2>Install</h2>
<ol class="steps">
<li>Download and unzip. Move the <b>HandChords</b> folder into your Ableton User Library.</li>
<li>Drag <b>Hand Chords</b> onto a MIDI track and put an instrument after it.</li>
<li>Press <b>Start</b>, or <b>Float</b> for a window that stays on top, and allow the camera.</li>
</ol>
<p>The <a href="tutorial.html">tutorial</a> has every gesture, a first exercise and fixes for common problems. A PDF copy is in the download.</p>
</div>
<div>
<h2>Requirements</h2>
<table>
<tr><td>Ableton Live</td><td>Suite, or Standard with Max for Live. Tested with Live 11.3.</td></tr>
<tr><td>System</td><td>macOS tested. Windows not tested yet.</td></tr>
<tr><td>Camera</td><td>Any webcam. A built-in laptop camera is fine.</td></tr>
<tr><td>Internet</td><td>Needed when the camera starts, to load the tracking model.</td></tr>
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
main{{max-width:860px}}
.top{{padding:44px 0 6px}} .top p{{font-size:19px;color:#dfe4ff;margin-top:12px;max-width:34em}}
h2{{margin:52px 0 14px;padding-top:18px;border-top:1px solid var(--line-faint)}}
h2 small{{font:400 13px var(--mono);color:var(--text-dim);margin-left:8px}}
ol,ul{{margin:0 0 14px;padding-left:22px}} li{{margin-bottom:6px}}
.split{{display:grid;grid-template-columns:1fr 1fr;border:1px solid var(--line-dim);background:var(--surface);margin:14px 0}}
.split div{{padding:14px 16px}} .split div+div{{border-left:1px dashed var(--line-dim)}}
.split b{{display:block;font:700 13px var(--mono);margin-bottom:3px}}
.split .l b{{color:var(--accent-2)}} .split .r b{{color:var(--func)}}
.note{{border:1px solid var(--warn);border-left-width:5px;padding:12px 16px;margin:16px 0;color:#f3f5ff;background:var(--bg-d)}}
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
  .bar{{display:none}} main{{max-width:none;padding:0}}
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
<main>
<div class="top"><h1>Hand Chords tutorial</h1>
<p>Everything you need to play chords in Ableton Live with your hands: setup, every gesture, a first exercise and fixes.</p></div>

<h2>1. Set up</h2>
<ol>
<li>Unzip the download and move the <b>HandChords</b> folder into your Ableton <b>User Library</b>. Keep its files together.</li>
<li>In Live, drag <b>Hand Chords</b> from the User Library onto a MIDI track and put any instrument after it on the same track.</li>
<li>Press <b>Start</b> to see the camera inside the device, or <b>Float</b> for a larger window that stays on top of Live. Allow camera access for Ableton Live if your system asks.</li>
<li>Choose <b>Key</b> and <b>Scale</b>. Arm the track if you want to record the chords.</li>
</ol>
<p>You need Live Suite, or Standard with Max for Live, a webcam, and an internet connection when the camera starts, because the hand-tracking model is loaded then.</p>

<h2>2. The two views</h2>
<div class="shots">
<figure><div class="frame"><div class="t"><span>Hand Chords, in the device</span><span>Start</span></div><img src="{img}device.png" alt="The device view: the camera picture on the left with both hands outlined, the chord name G, its numeral V and its notes on the right, and the settings below."></div>
<figcaption><b>Start</b> shows the picture in the device. The chord, its numeral and its notes are beside it, with the settings underneath.</figcaption></figure>
<figure><div class="frame"><div class="t"><span>Hand Chords</span><span>Float</span></div><img src="{img}float.png" alt="The floating window: a larger picture with the chord name A minor 7 written in the bottom left corner and the settings in a bar below."></div>
<figcaption><b>Float</b> moves it to a window that stays on top of Live, with the chord written on the picture. Press Start to bring it back.</figcaption></figure>
</div>
<p class="small">These pictures use drawn hands. In Live you see your camera, mirrored.</p>
<div class="split"><div class="l"><b>Left half: chord</b>Your left hand chooses which chord of the key.</div><div class="r"><b>Right half: play</b>Your right hand plays it and shapes it.</div></div>
<p>The dashed line down the middle decides a hand's job, so keep each hand on its side. White squares on the fingertips mark the fingers the device counts as raised. If one is missing, straighten that finger or turn your palm towards the camera.</p>

<h2 class="pb">3. Left hand: which chord <small>examples in C major / A minor</small></h2>
<div class="grid">{left_cards}</div>
<ul style="margin-top:12px">
<li><b>The chord stays chosen</b> when you make a fist or take the left hand away, so you can rest it.</li>
<li><b>Tilt the hand</b> more than about 30° to either side to swap major and minor: C becomes Cm, Dm becomes D.</li>
</ul>

<h2>4. Right hand: play and shape</h2>
<div class="grid r6">{right_cards}</div>
<table style="margin-top:14px">
<tr><th>Movement</th><th>What it does</th><th>MIDI</th></tr>
<tr><td>Raise or lower</td><td>Louder or softer: sets how hard the next chord is struck. The green bar at the edge of the picture shows the level. Under <b>Loud</b> you can give this job to the left hand, or switch it off.</td><td>Velocity</td></tr>
<tr><td>Tilt left or right</td><td>Brightness, if <b>CC</b> is ticked and your instrument listens to it.</td><td>CC 74</td></tr>
<tr><td>Leave the picture</td><td>The chord stops after a quarter of a second.</td><td>Note off</td></tr>
</table>
<div class="note"><b>What is CC?</b> Besides notes, MIDI can carry numbered control messages (control change, CC) that move a setting while a note is held. With <b>CC</b> ticked the device also sends CC 11, expression, so a held chord gets louder and softer as the hand moves, and CC 74, brightness, from the right hand's tilt. An instrument only reacts if it listens to those numbers. Notes and velocity work everywhere, so untick CC if nothing changes or the extra data gets in the way.</div>

<h2>5. First exercise: C, G, Am, F</h2>
<p>Set Key to C and Scale to Major. Hold one finger up on the right hand the whole time and change only the left hand, one bar each:</p>
<div class="grid ex">
<div class="g">{hand(0,1,0,0,0,"L")}<b>C</b><span>1 finger</span></div>
<div class="g">{hand(1,1,1,1,1,"L")}<b>G</b><span>5 fingers</span></div>
<div class="g">{hand(1,0,0,0,1,"L")}<b>Am</b><span>thumb + pinky</span></div>
<div class="g">{hand(0,1,1,1,1,"L")}<b>F</b><span>4 fingers</span></div>
</div>
<p style="margin-top:12px">When that feels steady, open three fingers on the right hand for seventh chords, and close it into a fist between chords to leave gaps.</p>

<div class="cols pb">
<div>
<h2>6. Controls</h2>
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
<h2>7. Getting it to track well</h2>
<ul>
<li>Light your hands from the front. A bright window behind you makes tracking unsteady.</li>
<li>Sit so both hands fit in the picture with your palms facing the camera.</li>
<li>A gesture has to hold for a moment (80 ms) before it plays, so make shapes clearly and don't rush between them.</li>
<li>Thumb detection is the least reliable. Make thumb gestures wide.</li>
<li>The picture shows frames per second. Below about 20 the response feels slow: close other apps that use the camera.</li>
</ul>
</div>
</div>

<h2>8. If something goes wrong</h2>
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
</main></body></html>"""

os.makedirs(f"{ROOT}/site", exist_ok=True)
open(f"{ROOT}/site/index.html", "w").write(SITE)
open(f"{ROOT}/site/tutorial.html", "w").write(tutorial(IMG_WEB))
open(f"{ROOT}/docs/tutorial.print.html", "w").write(tutorial(IMG_PRINT))
shutil.copyfile(f"{ROOT}/device/handchords.html", f"{ROOT}/site/demo.html")
print("ok")
