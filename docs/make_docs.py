#!/usr/bin/env python3
"""Generates docs/tutorial.html and site/index.html (shared hand pictograms)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/f0q/lowk-hands-chords"
DOWNLOAD_URL = REPO + "/raw/main/site/HandChords.zip"   # served from GitHub: binary uploads to the host are not automated yet
AMBER, CYAN = "#e0349c", "#6fae00"

def hand(T, I, M, R, P, side, color, size=64):
    # drawn as a right hand in the mirror view (thumb on the left); flipped for the left hand
    f = lambda on: color if on else "#c9c9c9"
    def finger(x, h, on):
        hh = h if on else 7
        return f'<rect x="{x}" y="{41-hh}" width="6.6" height="{hh+4}" rx="3.3" fill="{f(on)}"/>'
    th = 20 if T else 8
    parts = [
        f'<rect x="-3.3" y="{-th}" width="6.6" height="{th+4}" rx="3.3" fill="{f(T)}" transform="translate(17,56) rotate(-58)"/>',
        finger(15, 25, I), finger(23.2, 29, M), finger(31.4, 26, R), finger(39.6, 20, P),
        '<rect x="13.5" y="39" width="34" height="27" rx="8" fill="#e4e4e4"/>',
    ]
    flip = ' transform="translate(60,0) scale(-1,1)"' if side == "L" else ""
    return (f'<svg class="hand" width="{size}" height="{size*72//60}" viewBox="0 0 60 72" xmlns="http://www.w3.org/2000/svg">'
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
    ((0,0,0,0,0), "Silence",       "fist",      "Stops the chord."),
    ((0,1,0,0,0), "Triad",         "1 finger",  "Root position: C E G."),
    ((0,1,1,0,0), "1st inversion", "2 fingers", "Third in the bass: E G C."),
    ((0,1,1,1,0), "7th chord",     "3 fingers", "Adds the seventh: Cmaj7, Dm7, G7."),
    ((0,1,1,1,1), "9th chord",     "4 fingers", "Adds seventh and ninth: Cmaj9, Dm9, G9."),
    ((1,1,0,0,0), "+ bass note",   "thumb out", "With any of the above: adds the root one octave lower."),
]
def cards(rows, side, color, fmt):
    return "".join(f'<div class="card">{hand(*r[0], side, color)}{fmt(r)}</div>' for r in rows)
left_cards  = cards(LEFT, "L", AMBER, lambda r: f'<b>{r[1]}</b><span>{r[4]}</span><em>{r[2]} · {r[3]}</em>')
right_cards = cards(RIGHT, "R", CYAN, lambda r: f'<b>{r[1]}</b><span>{r[2]}</span>')

# ---------------------------------------------------------------- tutorial
TUT = f"""<!doctype html><html><head><meta charset="utf-8"><title>Hand Chords tutorial</title><style>
@page {{ size: A4; margin: 14mm 16mm 13mm; }}
@media screen {{ html {{ background:#e9e9ee }} body {{ max-width: 760px; margin: 24px auto !important; padding: 34px 40px; background:#fff; box-shadow:0 1px 6px rgba(0,0,0,.15) }} }}
tr {{ break-inside: avoid }}
body {{ font: 10.3pt/1.45 "Liberation Sans", Arial, Helvetica, sans-serif; color:#1b1b1b; margin:0 }}
h1 {{ font-size: 25pt; margin: 0 0 2pt; letter-spacing:-.4pt }}
.sub {{ color:#666; margin:0 0 12pt; font-size:11pt }}
h2 {{ font-size: 13pt; margin: 12pt 0 5pt; padding-top:6pt; border-top:1.2pt solid #1b1b1b; break-after:avoid }}
h2 small {{ font-weight:400; color:#777; font-size:9.5pt; margin-left:6pt }}
p {{ margin: 0 0 6pt }} ol,ul {{ margin: 0 0 6pt; padding-left: 16pt }} li {{ margin-bottom: 2pt }}
.grid {{ display:grid; gap:6pt; margin:7pt 0 }}
.g7 {{ grid-template-columns: repeat(7,1fr) }} .g6 {{ grid-template-columns: repeat(6,1fr) }}
.card {{ border:.8pt solid #d6d6d6; border-radius:6pt; padding:6pt 3pt 5pt; text-align:center; break-inside:avoid }}
.card b {{ display:block; font-size:11pt; margin-top:2pt }} .card span {{ display:block; color:#555; font-size:8.3pt }}
.card em {{ display:block; font-style:normal; font-size:8.3pt; color:#888; margin-top:1pt }}
.hand {{ display:block; margin:0 auto }}
table {{ border-collapse:collapse; width:100%; margin:5pt 0 7pt; font-size:9.6pt }}
td,th {{ text-align:left; padding:3.5pt 6pt; border-bottom:.6pt solid #ddd; vertical-align:top }} th {{ font-size:8.5pt; color:#666; text-transform:uppercase; letter-spacing:.4pt }}
.screen {{ display:flex; border:1pt solid #1b1b1b; border-radius:6pt; overflow:hidden; margin:6pt 0 8pt; height:46pt }}
.screen div {{ flex:1; padding:7pt 9pt; font-size:9.3pt }} .screen div+div {{ border-left:1pt dashed #999 }}
.screen b {{ display:block; font-size:8.5pt; letter-spacing:.8pt }}
.l b {{ color:{AMBER} }} .r b {{ color:{CYAN} }}
.note {{ background:#f3f3f3; border-radius:6pt; padding:7pt 9pt; font-size:9.5pt; break-inside:avoid }}
.two {{ display:grid; grid-template-columns:1fr 1fr; gap:14pt }}
.foot {{ color:#888; font-size:8.5pt; margin-top:12pt }}
.pb {{ break-before: page }}
</style></head><body>

<h1>Hand Chords</h1>
<p class="sub">Play chords in Ableton Live with your hands, through the camera. Tutorial for the early preview.</p>

<h2>1. Set up</h2>
<ol>
<li>Unzip the download and move the <b>HandChords</b> folder into your Ableton <b>User Library</b>. Keep the two files together in that folder.</li>
<li>In Live, drag <b>Hand Chords</b> from the User Library onto a MIDI track and put any instrument after it on the same track.</li>
<li>Press <b>Start</b> to see the camera inside the device, or <b>Float</b> for a larger window that stays on top of Live. You can switch between the two at any time; the picture goes dark for a second while it moves. Allow camera access for Ableton Live if your system asks.</li>
<li>Choose <b>Key</b> and <b>Scale</b> in the device. Arm the track or set its monitor to In if you want to record the chords.</li>
</ol>
<p>You need Ableton Live with Max for Live (Suite, or Standard with the Max for Live add-on), a webcam, and an internet connection when you press Start, because the hand-tracking model is downloaded then.</p>

<h2>2. The picture</h2>
<p>You see yourself mirrored, with a dashed line down the middle. Which half a hand is in decides its job.</p>
<div class="screen"><div class="l"><b>CHORD · LEFT HALF</b>Your left hand chooses which chord of the key.</div><div class="r"><b>PLAY · RIGHT HALF</b>Your right hand plays it and shapes it.</div></div>
<p>In the device the current chord, its Roman numeral and its notes are shown next to the picture. In the floating window they are written on the picture, bottom left. White squares on the fingertips show which fingers the device counts as raised. If one is missing, straighten that finger or turn your palm more towards the camera.</p>

<h2>3. Left hand: which chord <small>examples in C major · A minor</small></h2>
<div class="grid g7">{left_cards}</div>
<ul>
<li><b>The chord stays chosen</b> when you make a fist or take the left hand away, so you can rest it.</li>
<li><b>Tilt the hand</b> more than about 30° to either side to swap major and minor: C becomes Cm, Dm becomes D.</li>
</ul>

<h2>4. Right hand: play and shape</h2>
<div class="grid g6">{right_cards}</div>
<table>
<tr><th>Movement</th><th>What it does</th><th>MIDI</th></tr>
<tr><td>Raise or lower the hand</td><td>Louder or softer: sets how hard the next chord is struck. The green bar at the edge of the picture shows the level. Under <b>Loud</b> you can give this job to the left hand instead, or switch it off.</td><td>Velocity (and CC 11)</td></tr>
<tr><td>Tilt the hand left or right</td><td>Brightness, if <b>CC</b> is ticked and your instrument listens to it.</td><td>CC 74</td></tr>
<tr><td>Hand leaves the picture</td><td>The chord stops after a quarter of a second.</td><td>Note off</td></tr>
</table>
<p class="note"><b>What is CC?</b> Besides notes, MIDI can carry numbered control messages (control change, CC) that move a setting while a note is held. With <b>CC</b> ticked the device sends CC 11, expression, so a held chord gets louder and softer as the hand moves, and CC 74, brightness, from the right hand's tilt. An instrument only reacts if it listens to those numbers. Notes and velocity work everywhere, so untick CC if you hear nothing change or the extra data gets in the way.</p>

<h2>5. First exercise: I – V – vi – IV in C major</h2>
<p>Set Key to C and Scale to Major. Hold one finger up on the right hand the whole time, then change only the left hand, one bar each:</p>
<div class="grid g7">
<div class="card">{hand(0,1,0,0,0,"L",AMBER)}<b>C</b><span>1 finger</span></div>
<div class="card">{hand(1,1,1,1,1,"L",AMBER)}<b>G</b><span>5 fingers</span></div>
<div class="card">{hand(1,0,0,0,1,"L",AMBER)}<b>Am</b><span>thumb + pinky</span></div>
<div class="card">{hand(0,1,1,1,1,"L",AMBER)}<b>F</b><span>4 fingers</span></div>
</div>
<p>When that feels steady, open three fingers on the right hand for seventh chords, and close the right hand into a fist between chords to leave gaps.</p>

<div class="two pb">
<div>
<h2>6. Controls</h2>
<table>
<tr><td><b>Start</b></td><td>Camera and tracking inside the device. Also brings the picture back from the floating window.</td></tr>
<tr><td><b>Float</b></td><td>Moves the picture to a larger window that stays on top of Live, with the chord and its notes written on it.</td></tr>
<tr><td><b>Stop</b></td><td>Camera off. Releases any sounding notes.</td></tr>
<tr><td><b>Help</b></td><td>Opens this tutorial.</td></tr>
<tr><td><b>Key, Scale</b></td><td>The key the seven chords are built from.</td></tr>
<tr><td><b>Oct</b></td><td>Moves everything an octave down or up.</td></tr>
<tr><td><b>Loud</b></td><td>Which hand's height sets loudness: right, left, or fixed.</td></tr>
<tr><td><b>Camera</b></td><td>Chooses the camera. The choice is remembered, and a phone camera is skipped unless you pick it.</td></tr>
<tr><td><b>CC</b></td><td>Also sends CC 11 and CC 74. See section 4.</td></tr>
</table>
</div>
<div>
<h2>7. Getting it to track well</h2>
<ul>
<li>Light your hands from the front. A bright window behind you makes tracking unsteady.</li>
<li>Sit so both hands fit in the picture with your palms facing the camera.</li>
<li>Keep each hand in its own half. A hand that crosses the line changes job.</li>
<li>A gesture has to hold for a moment (80 ms) before it plays, so make shapes clearly and don't rush between them.</li>
<li>The status line shows frames per second. Below about 20 the response feels slow: close other camera apps.</li>
</ul>
</div>
</div>

<h2>8. If something goes wrong</h2>
<table>
<tr><th>What you see</th><th>What to try</th></tr>
<tr><td>Live closes when the camera view opens</td><td>Seen once on Live 11.3 running through Rosetta on an Apple silicon Mac, in a build that opened the view while the device was loading. Not seen since the view opens on Start. Save your set before the first Start. If it happens, quit Live, select it in Finder, choose Get Info, untick <i>Open using Rosetta</i>, and try again.</td></tr>
<tr><td>"Camera blocked" in red</td><td>Allow the camera for Ableton Live in your system privacy settings, then press Stop and Start.</td></tr>
<tr><td>"Tracking failed to load"</td><td>Check the internet connection, then press Stop and Start.</td></tr>
<tr><td>Nothing appears after Start or Float</td><td>Press Stop, wait a second, and press it again. Make sure <i>handchords.html</i> is in the same folder as the device.</td></tr>
<tr><td>It starts on the wrong camera</td><td>Pick the right one under Camera once. It is remembered from then on.</td></tr>
<tr><td>Picture works but no sound</td><td>Put an instrument after the device, show the left hand once to choose a chord, and open at least one finger on the right hand.</td></tr>
<tr><td>Wrong chord now and then</td><td>Watch the white fingertip squares. Thumb detection is the least reliable, so make thumb gestures wide.</td></tr>
</table>

<p class="foot">Free for non-commercial use (PolyForm Noncommercial 1.0.0) · Hand Chords early preview · hchords.lowk.cc · source and issues: {REPO.replace("https://","")}</p>
</body></html>"""
open(f"{ROOT}/docs/tutorial.html", "w").write(TUT)

# ---------------------------------------------------------------- website
DL = f'<a class="btn main" href="{DOWNLOAD_URL}">Download for Mac and Windows</a>'
SITE = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hand Chords: play chords in Ableton Live with your hands</title>
<meta name="description" content="A Max for Live device that turns hand gestures in front of your camera into MIDI chords for any instrument in Ableton Live.">
<style>
:root {{ --bg:#070b2e; --fg:#f3f5ff; --mut:#aab6ee; --line:#2c3680; --amber:#ff4fb8; --cyan:#b4f23d; --surface:#10175a; --pink2:#ff9bd6 }}
* {{ box-sizing:border-box }}
body {{ margin:0; background:var(--bg); color:var(--fg); font:17px/1.55 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif }}
h1,h2,.tag,a.btn,.card b,.split b {{ font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace }}
main {{ max-width:880px; margin:0 auto; padding:0 22px 70px }}
header {{ padding:72px 0 34px }}
.tag {{ font-size:13px; letter-spacing:1.2px; text-transform:uppercase; color:var(--cyan) }}
h1 {{ font-size:clamp(36px,7vw,62px); line-height:1.05; letter-spacing:1px; margin:10px 0 16px }}
.lead {{ font-size:20px; color:#dfe4ff; max-width:620px; margin:0 0 28px }}
.btns {{ display:flex; flex-wrap:wrap; gap:10px }}
a.btn, span.btn {{ display:inline-block; padding:12px 18px; border-radius:0; border:2px solid #5566c4; background:#1a2374; color:var(--fg); text-decoration:none; font-weight:600; font-size:16px }}
a.btn.main {{ background:var(--amber); color:#1c0618; border-color:var(--amber); box-shadow:4px 4px 0 #b81f84 }}
span.btn.soon {{ border-style:dashed; color:var(--mut); font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace }}
a.btn:hover {{ border-color:#8ea4ff }} a.btn.main:hover {{ filter:brightness(1.08) }}
.small {{ color:var(--mut); font-size:14px; margin-top:12px }}
h2 {{ font-size:21px; color:var(--pink2); margin:54px 0 14px; padding-top:22px; border-top:1px solid var(--line) }}
.split {{ display:grid; grid-template-columns:1fr 1fr; border:1px solid #5566c4; background:var(--surface) }}
.split div {{ padding:18px 20px }} .split div+div {{ border-left:1px dashed #55575c }}
.split b {{ display:block; font-size:12px; letter-spacing:1.4px; margin-bottom:4px }}
.l b {{ color:var(--amber) }} .r b {{ color:var(--cyan) }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(104px,1fr)); gap:10px; margin:14px 0 }}
.card {{ background:var(--surface); border:1px solid var(--line); border-radius:0; padding:12px 6px 10px; text-align:center }}
.card b {{ display:block; margin-top:4px }} .card span, .card em {{ display:block; font-size:13px; color:var(--mut); font-style:normal }}
.hand {{ display:block; margin:0 auto }}
ol {{ padding-left:22px }} li {{ margin-bottom:6px }}
footer {{ margin-top:60px; padding-top:20px; border-top:1px solid var(--line); color:var(--mut); font-size:14px }}
a {{ color:var(--pink2) }}
@media (max-width:560px) {{ .split {{ grid-template-columns:1fr }} .split div+div {{ border-left:0; border-top:1px dashed #55575c }} header {{ padding-top:44px }} }}
</style></head><body><main>
<header>
<div class="tag">LOWK · Max for Live MIDI device · early preview</div>
<h1>Hand Chords</h1>
<p class="lead">Play chords in Ableton Live with your hands. The camera reads your fingers and sends MIDI to whatever instrument comes next on the track.</p>
<div class="btns">
{DL}
<a class="btn" href="tutorial.html">Tutorial</a>
<a class="btn" href="{REPO}">GitHub</a>
</div>
<p class="small">Free for non-commercial use. Needs Ableton Live with Max for Live, a webcam, and an internet connection when you press Start.</p>
</header>

<h2>How you play it</h2>
<div class="split"><div class="l"><b>LEFT HAND · CHORD</b>Raise one to five fingers to choose the chord of the key. Tilt the hand to swap major and minor.</div>
<div class="r"><b>RIGHT HAND · PLAY</b>Open fingers to sound the chord and choose its shape. Make a fist for silence. Height sets loudness.</div></div>

<h2>Left hand: the seven chords</h2>
<div class="grid">{left_cards}</div>
<p class="small">Chord names shown for C major · A minor. Pick any key and scale in the device.</p>

<h2>Right hand: how it sounds</h2>
<div class="grid">{right_cards}</div>

<h2>Install</h2>
<ol>
<li>Download and unzip (the tutorial PDF is inside), then move the <b>HandChords</b> folder into your Ableton User Library.</li>
<li>Drag <b>Hand Chords</b> onto a MIDI track and put any instrument after it.</li>
<li>Press <b>Start</b>, or <b>Float</b> for a window that stays on top, and allow the camera.</li>
</ol>
<p>The <a href="tutorial.html">tutorial</a> covers every gesture, a first exercise, and what to do if something goes wrong.</p>

<footer>Hand tracking by MediaPipe, running on your computer: the camera picture is not uploaded. Source, issues and credits on <a href="{REPO}">GitHub</a>. Licensed under PolyForm Noncommercial 1.0.0. Part of <a href="https://lowk.cc">LOWK</a>.</footer>
</main></body></html>"""
open(f"{ROOT}/site/index.html", "w").write(SITE)
print("ok")
