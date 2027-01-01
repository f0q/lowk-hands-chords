#!/usr/bin/env python3
"""Generates the website (site/index.html, site/tutorial.html, site/demo.html)
and the print version of the tutorial (docs/tutorial.print.html -> tutorial.pdf).

Look: LOWK (navy, pink, lime, monospace headings, square corners, hard shadows).
The hero of the site is the device page itself, running in demo mode.
"""
import os, shutil, re, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/f0q/lowk-hands-chords"
DOWNLOAD_URL = REPO + "/raw/main/site/HandChords.zip"      # binary uploads to the host are not automated yet
IMG_WEB = "https://raw.githubusercontent.com/f0q/lowk-hands-chords/main/docs/img/"
IMG_PRINT = "file://" + ROOT + "/docs/img/"
SITE_URL = "https://hchords.lowk.cc/"
# Sign-up for news. The form posts to site/subscribe.php (hand-written, uploaded with the pages), which adds the
# address to the owner's Resend contacts. The Resend key is in a file on the server outside public_html, never here.
# Set this False if that file is ever removed: a form that cannot save addresses must not be published.
SIGNUP_ON = True
SIGNUP = """<section class="news" id="news">
<div><h2>News</h2><p>One short email when a new version is out. Nothing else.</p></div>
<form action="subscribe.php" method="post">
<label for="mail">Your email</label>
<div class="row"><input id="mail" type="email" name="email" required maxlength="254" autocomplete="email" placeholder="you@example.com"><button class="btn go" type="submit">Sign up</button></div>
<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<p class="small" id="newsmsg" role="status">Every email has a link to unsubscribe.</p>
</form>
<script>
(() => { const m = { ok:'You are on the list. Thank you.', bad:'That address does not look right. Please check it.',
  busy:'Too many tries from here. Please try again in an hour.', down:'Sign-up is not working right now. Please try again later.' }
  [new URLSearchParams(location.search).get('news')];
  if (m){ const p = document.getElementById('newsmsg'); p.textContent = m; p.className = 'small say'; } })();
</script>
</section>
""" if SIGNUP_ON else ""

def META(title, desc, page=""):
    """Favicon and link-preview tags, the same on every page."""
    return (f'<link rel="icon" href="favicon.svg" type="image/svg+xml">\n'
            f'<meta property="og:type" content="website"><meta property="og:url" content="{SITE_URL}{page}">\n'
            f'<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">\n'
            f'<meta property="og:image" content="{IMG_WEB}social.png"><meta name="twitter:card" content="summary_large_image">')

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
.bar div{max-width:1080px;margin:0 auto;padding:2px 24px;display:flex;justify-content:space-between;align-items:center;gap:16px}
.mark{font:700 19px var(--mono);letter-spacing:.5px;color:var(--text);text-decoration:none}
.mark i{font-style:normal;color:var(--accent)}
.bar nav{display:flex;flex-wrap:wrap;gap:0 20px;font:14px var(--mono)}
@media (max-width:560px){.bar div{flex-direction:column;align-items:flex-start;gap:0;padding-top:10px;padding-bottom:4px} .bar nav{gap:0 18px} .bar nav a.gh{display:none}}
.bar nav a{color:var(--text-dim);text-decoration:none;display:inline-flex;align-items:center;min-height:44px;border-bottom:2px solid transparent;border-top:2px solid transparent}
.bar nav a:hover,.bar nav a.here{color:var(--text);border-bottom-color:var(--accent)}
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
@media (max-width:560px){td:first-child{white-space:normal} th,td{padding:8px 8px} table{font-size:14px}}
td{color:#dfe4ff}
footer{border-top:1px solid var(--line-faint);margin-top:72px;padding-top:20px;font-size:14px;color:var(--text-dim)}
"""

BAR = lambda here: f"""<header class="bar"><div>
<a class="mark" href="./">LOWK <i>hands</i></a>
<nav><a href="./#install">Download</a><a href="play.html"{' class="here"' if here == 'play' else ''}>Karaoke</a><a href="tutorial.html"{' class="here"' if here == 'tutorial' else ''}>Tutorial</a><a href="songs.html"{' class="here"' if here == 'songs' else ''}>Songbook</a><a class="gh" href="{REPO}">GitHub</a></nav>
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
    ("Knobs", "Map tilt and Map height hand the right hand to any knob or slider in Live: a filter, a volume, a fader. That is how a held chord swells or opens up."),
    ("Views", "The camera picture with your hands outlined, inside the device or in a window that stays on top of Live."),
    ("Response", "A shape has to hold for 80 ms before it plays, so chords land about a tenth of a second after your hand. Good for pads and slow changes, not for tight rhythm."),
    ("Source", "One web page and a small Max patch, free for non-commercial use. Read it and build your own gestures on it."),
]
spec_rows = "".join(f"<div><dt>{t}</dt><dd>{d}</dd></div>" for t, d in SPEC)

SITE = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hand Chords: play chords in Ableton Live with your hands</title>
<meta name="description" content="A free Max for Live device that turns hand gestures in front of your camera into MIDI chords for any instrument in Ableton Live. Try it in the browser.">
{META("Hand Chords: play chords in Ableton Live with your hands", "A free Max for Live device that turns hand gestures in front of your camera into MIDI chords for any instrument in Ableton Live. Try it in the browser.")}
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
.news{{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:end;margin-top:64px;padding:26px 0 8px;border-top:1px dashed var(--line-dim)}}
.news h2{{margin:0 0 8px;color:var(--func)}} .news p{{margin:0}}
.news label{{display:block;font:700 13px var(--mono);color:var(--text-dim);margin-bottom:6px}}
.news .row{{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:10px}}
.news input{{flex:1 1 220px;min-width:0;font:16px var(--mono);padding:10px 12px;color:var(--text);background:var(--inset);border:2px solid var(--line-dim);border-radius:0}}
.news input::placeholder{{color:var(--line-dim)}}
.news input:focus-visible{{outline:2px solid var(--func);outline-offset:2px;border-color:var(--line)}}
.news button{{cursor:pointer;border-radius:0}}
.news .hp{{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}} .news .say{{color:var(--func);font-weight:700}}
@media (max-width:820px){{.news{{grid-template-columns:1fr;gap:16px}}}}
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
<div class="row"><a class="btn go" href="{DOWNLOAD_URL}">Download Hand Chords</a><a class="btn" href="demo.html">Try Hand Chords in your browser</a><a class="btn" href="play.html">Try karaoke</a></div>
<span class="small">Free Max for Live device for Live 11 or 12 on macOS and Windows. A 9 MB zip. <a href="tutorial.html">Read the tutorial</a></span>
</div>
</section>

<section class="stage" aria-label="Try Hand Chords">
<div class="frame">
<div class="t"><span>Hand Chords</span><span>running in your browser</span></div>
<iframe src="demo.html?demo" allow="camera" title="Hand Chords running in the browser. Drawn hands play C, G, A minor and F. Press Use my camera to play it yourself."></iframe>
</div>
<p class="cap"><span>Drawn hands are playing C, G, Am, F. Click the picture to hear them, and pick one of twelve sounds above it.</span><span>Press <b>Use my camera</b> to play it yourself. The picture stays on your computer.</span></p>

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
<p class="small">Height sets velocity. Tilt can send brightness to instruments that listen for it. In Live, <b>Map height</b> and <b>Map tilt</b> let them move any knob you pick.</p>
</div>
</div>
<hr class="rule">
</section>

<h2>What it does</h2>
<dl class="spec">{spec_rows}</dl>

<div class="two">
<div>
<h2 id="install">Install</h2>
<ol class="steps">
<li>Download and unzip. Move the <b>HandChords</b> folder into your Ableton User Library.</li>
<li>Drag <b>Hand Chords</b> onto a MIDI track and put an instrument after it.</li>
<li>Press <b>Start</b>, or <b>Float</b> for a window that stays on top, and allow the camera.</li>
</ol>
<p class="dim" style="margin-top:12px">The <a href="tutorial.html">tutorial</a> has every gesture, a first exercise and fixes for common problems. The <a href="songs.html">songbook</a> has ten songs written out for both hands, each in a simple and a fuller version. A PDF of the songbook is in the download. To sing while you play, <a href="play.html">Karaoke</a> puts the words and the hand shapes over your camera picture and follows your hands.</p>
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
{SIGNUP}{FOOT}
</main></body></html>"""

# ------------------------------------------------------------------ tutorial (screen: LOWK dark, print: light)
def tutorial(img):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hand Chords tutorial</title>
<meta name="description" content="How to play chords in Ableton Live with your hands: setup, every gesture, a first exercise and fixes.">
{META("Hand Chords tutorial", "How to play chords in Ableton Live with your hands: setup, every gesture, a first exercise and fixes.", "tutorial.html")}
<style>{CSS}
main.doc{{max-width:1080px;display:grid;grid-template-columns:200px minmax(0,1fr);gap:56px;align-items:start}}
.rail{{position:sticky;top:20px;padding-top:52px;font:13px/1.35 var(--mono)}}
.rail b{{display:block;color:var(--text-dim);font-weight:400;margin-bottom:10px}}
.rail a{{display:block;color:var(--text-dim);text-decoration:none;padding:5px 0 5px 12px;border-left:1px solid var(--line-faint)}}
.rail a:hover{{color:var(--text)}} .rail a.on{{color:var(--text);border-left-color:var(--accent)}}
.col{{min-width:0;max-width:720px}} .col>p,.col>ul,.col>ol{{max-width:68ch}} .col p,.col li,.col figcaption{{max-width:68ch}}
h2.lh{{color:var(--accent-2)}} h2.rh{{color:var(--func)}}
@media (max-width:860px){{main.doc{{grid-template-columns:minmax(0,1fr);gap:0}} .rail{{position:sticky;top:0;z-index:2;display:flex;gap:20px;overflow-x:auto;white-space:nowrap;padding:0 24px;margin:0 -24px;background:var(--bg);border-bottom:1px solid var(--line-faint);scrollbar-width:none}} .rail b{{display:none}} .rail a,.rail a.on{{border-left:0;padding:13px 0 11px;border-bottom:2px solid transparent}} .rail a.on{{border-bottom-color:var(--accent)}}}}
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
<tr><td>Raise or lower</td><td>Louder or softer: sets how hard the next chord is struck. The green bar at the edge of the picture shows the level. Under <b>Loud</b> you can give this job to the left hand, or switch it off. With <b>Map height</b> the right hand's height also moves a knob you pick, whatever <b>Loud</b> is set to (see below).</td><td>Velocity</td></tr>
<tr><td>Tilt left or right</td><td>Brightness, if <b>CC</b> is ticked and your instrument listens to it. With <b>Map tilt</b> it moves a knob you pick (see below).</td><td>CC 74</td></tr>
<tr><td>Leave the picture</td><td>The chord stops after a quarter of a second.</td><td>Note off</td></tr>
</table>
<div class="note"><b>What is CC?</b> Besides notes, MIDI can carry numbered control messages (control change, CC) that move a setting while a note is held. With <b>CC</b> ticked the device also sends CC 11, expression, so a held chord gets louder and softer as the hand moves, and CC 74, brightness, from the right hand's tilt. An instrument only reacts if it listens to those numbers. Notes and velocity work everywhere, so untick CC if nothing changes or the extra data gets in the way.</div>
<p><b>Move a held chord.</b> Velocity is set when a chord starts, so on an instrument that ignores CC 11, height only changes the next chord. To swell a chord you are holding on any instrument, map height to a volume: the instrument's own volume, or the gain of a Utility device placed after it. Set that volume where the loudest point should be, then map it. Map tilt to a filter cutoff for a brightness sweep on instruments that ignore CC 74.</p>
<ol>
<li>Press <b>Start</b> or <b>Float</b>, then <b>Map tilt</b> or <b>Map height</b>. The button turns pink and reads <i>Pick knob</i>.</li>
<li>Click any knob or slider in Live: an instrument's volume, a filter, a track fader. The one that was already selected is skipped, so click another first, then that one. The button reads <i>Tilt: on</i> or <i>Height: on</i>.</li>
<li>Play. The right hand moves that control, with or without <b>CC</b> ticked.</li>
<li>Press the button again to let go.</li>
</ol>
<p>The knob starts from where it was when you clicked it. Tilt: an upright hand leaves it there, leaning left or right turns it down or up. Height: a raised hand leaves it there, lowering the hand turns it down.</p>
<p>The number box next to each button, 0 to 100, sets how far the knob travels. At 100, tilt covers half the knob's range each way and height goes all the way down. Tilt starts at 100, height at a gentle 40. The numbers are saved with the set; the knob is picked again after you reopen it.</p>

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
<tr><td>Map tilt, Map height</td><td>Hand the right hand's tilt or height to a knob you click in Live. Press again to let go. See section 4.</td></tr>
<tr><td>Number box next to a Map button</td><td>How far the knob moves, 0 to 100. Saved with the set.</td></tr>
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
<tr><td>Map button stays<br>on Pick knob</td><td>The control that was already selected is skipped. Click another control, then the one you want. The camera must be running for the hand to move it.</td></tr>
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
def chord(key, scale, deg, voicing=1, flip=False):
    """Name and numeral of scale degree deg (1-7) in a voicing (1 triad, 2 first inversion,
    3 seventh, 4 ninth), spelled with sharps exactly like the device does."""
    sc = SCALES[scale]; k = NOTE.index(key); d = deg - 1
    sp = lambda i: sc[i % 7] + 12 * (i // 7)
    r, t, f, sv = sp(d), sp(d + 2), sp(d + 4), sp(d + 6)
    third, fifth, sev = t - r, f - r, sv - r
    if flip:                                   # tilted left hand: swap major and minor, as buildChord does
        if third == 4: third, sev = 3, 10
        else: third, fifth = 4, (7 if fifth == 6 else fifth)
    dim = (third, fifth) == (3, 6)
    root = NOTE[(k + r) % 12]
    if voicing <= 2:
        name = root + ("dim" if dim else ("m" if third == 3 else ""))
        if voicing == 2: name += "/" + NOTE[(k + r + third) % 12]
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
           f'<ul class="chips"><li>Key {key}</li><li>Scale {scale}</li></ul>',
           f'<p class="small np"><a href="play.html?song={slug(title)}">Play along in your browser</a></p>']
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
{META("Hand Chords songbook", "Ten well-known songs written out as two-hand shapes for Hand Chords, in a simple and a fuller version, with the key and scale to set.", "songs.html")}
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
@media (max-width:860px){{main.doc{{grid-template-columns:minmax(0,1fr);gap:0}} .rail{{position:sticky;top:0;z-index:2;display:flex;gap:20px;overflow-x:auto;white-space:nowrap;padding:0 24px;margin:0 -24px;background:var(--bg);border-bottom:1px solid var(--line-faint);scrollbar-width:none}} .rail b{{display:none}} .rail a,.rail a.on{{border-left:0;padding:13px 0 11px;border-bottom:2px solid transparent}} .rail a.on{{border-bottom-color:var(--accent)}}}}
@page{{size:A4;margin:13mm 15mm 12mm}}
@media print{{
  :root{{--bg:#fff;--bg-d:#f1f2fa;--surface:#f6f7fd;--surface-2:#eceefb;--line:#1a2374;--line-dim:#7d8bd6;--line-faint:#c9cff0;
    --text:#0d1140;--text-dim:#4a5296;--accent:#d11a8a;--accent-2:#c0177e;--func:#3f7a00;--hl:#e0349c;--hr:#6fae00;--ho:#c5cae6;--hp:#dfe2f3}}
  html,body{{background:#fff}} body{{font:10pt/1.4 "Liberation Sans",Arial,Helvetica,sans-serif}}
  .bar,.rail,.np{{display:none}} main.doc{{display:block;max-width:none;padding:0}} .col{{max-width:none}}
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
<p class="small" style="margin-top:12px;max-width:68ch">These are the main chord loops, simplified to the seven chords the device plays, without melody or words. The fuller versions are arrangements made for this instrument, not transcriptions of the records. For songs with their words, see <a href="play.html">Karaoke</a>.</p>
{songs}
{FOOT}
</div></main></body></html>"""

# ------------------------------------------------------------------ karaoke (words and hand shapes over the picture, follows the hands)
# Old songs whose words and tunes are in the public domain. One string per sung line.
# [degree:beats] stands where the chord changes; [degree!:beats] is the same chord with the left
# hand tilted (major and minor swapped). Text before the first tag of a line is a pickup.
# An empty string is a gap between verses. bpm counts the beats used in the tags.
# Fields: address name, title, credit, key, scale, bpm, beats counted in, level, lines. Easiest first.
PLAY_SONGS = [
    ("amazing-grace", "Amazing Grace", "Words by John Newton, 1779", "G", "Major", 84, 3, "Easy", [
        "A-[1:6]mazing grace, how [4:3]sweet the [1:3]sound,",
        "that [1:6]saved a wretch like [5:6]me.",
        "I [1:6]once was lost, but [4:3]now am [1:3]found,",
        "was [1:3]blind, but [5:3]now I [1:6]see.",
        "",
        "'Twas [1:6]grace that taught my [4:3]heart to [1:3]fear,",
        "and [1:6]grace my fears re-[5:6]lieved.",
        "How [1:6]precious did that [4:3]grace ap-[1:3]pear",
        "the [1:3]hour I [5:3]first be-[1:6]lieved.",
    ]),
    ("swing-low", "Swing Low, Sweet Chariot", "Wallis Willis, before 1862", "D", "Major", 84, 4, "Easy", [
        "[1:4]Swing low, sweet [4:2]chari-[1:2]ot,",
        "[1:4]coming for to carry me [5:4]home.",
        "[1:4]Swing low, sweet [4:2]chari-[1:2]ot,",
        "[1:2]coming for to [5:2]carry me [1:4]home.",
        "",
        "I [1:4]looked over Jordan, and [4:2]what did I [1:2]see,",
        "[1:4]coming for to carry me [5:4]home?",
        "A [1:4]band of angels [4:2]coming after [1:2]me,",
        "[1:2]coming for to [5:2]carry me [1:4]home.",
    ]),
    ("auld-lang-syne", "Auld Lang Syne", "Words by Robert Burns, 1788", "C", "Major", 96, 4, "Easy", [
        "Should [1:4]auld acquaintance [5:4]be forgot,",
        "and [1:4]never brought to [4:4]mind?",
        "Should [1:4]auld acquaintance [5:4]be forgot,",
        "and [4:2]auld [5:2]lang [1:4]syne?",
        "",
        "For [1:4]auld lang [5:4]syne, my dear,",
        "for [1:4]auld lang [4:4]syne,",
        "we'll [1:4]take a cup o' [5:4]kindness yet,",
        "for [4:2]auld [5:2]lang [1:4]syne.",
    ]),
    ("oh-susanna", "Oh! Susanna", "Stephen Foster, 1848", "C", "Major", 104, 4, "Easy", [
        "I [1:4]come from Alabama",
        "with my [1:2]banjo on my [5:2]knee,",
        "I'm [1:4]going to Louisiana,",
        "my [5:2]true love for to [1:2]see.",
        "It [1:4]rained all night the day I left,",
        "the [1:2]weather it was [5:2]dry,",
        "the [1:4]sun so hot I froze to death,",
        "Su-[5:2]sanna, don't you [1:2]cry.",
        "",
        "[4:4]Oh! Susanna,",
        "[1:2]oh don't you [5:2]cry for me,",
        "for I [1:4]come from Alabama",
        "with my [5:2]banjo on my [1:2]knee.",
    ]),
    ("saints", "When the Saints Go Marching In", "Traditional", "C", "Major", 168, 4, "Fast", [
        "Oh when the [1:8]saints go marching in,",
        "oh when the [1:8]saints go marching in,",
        "oh when the [1:8]saints go marching [5:8]in,",
        "oh Lord, I [1:8]want to be in that [4:8]number,",
        "oh when the [1:4]saints go [5:4]marching [1:8]in.",
    ]),
    ("greensleeves", "Greensleeves", "Traditional, 16th century", "A", "Minor", 126, 3, "Uses the tilt", [
        "A-[1:3]las, my [3:3]love, you [7:3]do me [5:3]wrong",
        "to [1:6]cast me off dis-[5!:6]courteously,",
        "for [1:3]I have [3:3]loved you [7:3]well and [5:3]long,",
        "de-[1:3]lighting [5!:3]in your [1:6]company.",
        "",
        "[3:6]Greensleeves was [7:3]all my [5:3]joy,",
        "[1:6]Greensleeves was [5!:6]my delight,",
        "[3:6]Greensleeves was my [7:3]heart of [5:3]gold,",
        "and [1:3]who but my [5!:3]lady [1:6]Greensleeves.",
    ]),
    ("happy-birthday", "Happy Birthday to You", "Patty and Mildred Hill, 1893", "C", "Major", 80, 3, "Easy", [
        "Happy [1:3]birthday to [5:3]you,",
        "happy [5:3]birthday to [1:3]you,",
        "happy [1:3]birthday, dear [4:3]friend,",
        "happy [1:2]birthday [5:1]to [1:3]you!",
    ]),
    ("jingle-bells", "Jingle Bells", "James Lord Pierpont, 1857", "C", "Major", 84, 4, "Easy", [
        "[1:4]Jingle bells, jingle bells,",
        "[1:4]jingle all the way,",
        "[4:2]oh what fun it [1:2]is to ride",
        "in a [2:2]one-horse open [5:2]sleigh, hey!",
        "",
        "[1:4]Jingle bells, jingle bells,",
        "[1:4]jingle all the way,",
        "[4:2]oh what fun it [1:2]is to ride",
        "in a [5:2]one-horse open [1:2]sleigh.",
    ]),
    ("twinkle-twinkle", "Twinkle Twinkle Little Star", "Words by Jane Taylor, 1806", "C", "Major", 84, 4, "Easy", [
        "[1:4]Twinkle, twinkle, [4:2]little [1:2]star,",
        "[4:2]how I [1:2]wonder [5:2]what you [1:2]are.",
        "[1:2]Up a-[4:2]bove the [1:2]world so [5:2]high,",
        "[1:2]like a [4:2]diamond [1:2]in the [5:2]sky.",
        "[1:4]Twinkle, twinkle, [4:2]little [1:2]star,",
        "[4:2]how I [1:2]wonder [5:2]what you [1:2]are.",
    ]),
    # Only the opening printed by Robert W. Gordon in Adventure magazine in 1925. Later versions
    # (Ashley 1933, Lomax 1937, the Animals 1964) have other words: do not mix them in.
    ("house-of-the-rising-sun", "House of the Rising Sun", "Traditional, words as printed in 1925", "A", "Minor", 84, 3, "Uses the tilt", [
        "There [1:3]is a [3:3]house in [4!:3]New Or-[6:3]leans,",
        "it's [1:3]called the [3:3]Rising [5!:6]Sun.",
        "It's [1:3]been the [3:3]ruin of [4!:3]many a poor [6:3]girl,",
        "great [1:3]God, and [5!:3]I for [1:6]one.",
        "",
        "There [1:3]is a [3:3]house in [4!:3]New Or-[6:3]leans,",
        "it's [1:3]called the [3:3]Rising [5!:6]Sun.",
        "It's [1:3]been the [3:3]ruin of [4!:3]many a poor [6:3]girl,",
        "great [1:3]God, and [5!:3]I for [1:6]one.",
    ]),
]
# The songbook's songs can be played along to as chords only: the simple loop, one chord a bar,
# sixteen bars. Play-along tempo in beats a minute, four beats to the bar.
BOOK_BPM = {"Let It Be": 72, "Stand by Me": 118, "No Woman, No Cry": 78, "With or Without You": 110, "Zombie": 84,
            "Perfect": 64, "Riptide": 102, "Knockin' on Heaven's Door": 70, "Don't Stop Believin'": 118, "Counting Stars": 122}
# More chords-only loops that are not in the songbook: title, artist, key, scale, part, bpm, beats a chord, degrees.
PLAY_LOOPS = [
    ("Somebody That I Used to Know", "Gotye", "D", "Minor", "Verse and chorus", 129, 2, [1, 7] * 8 + [1, 7, 6, 7] * 4),
]
PLAY_TAG = re.compile(r"\[(\d)(!?):(\d+)\]")
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("'", "")).strip("-")
def play_line(s, key, scale):
    parts = PLAY_TAG.split(s)
    out = [{"t": parts[0]}] if parts[0] else []
    for j in range(1, len(parts), 4):
        d, f, b = int(parts[j]), bool(parts[j + 1]), int(parts[j + 2])
        out.append({"t": parts[j + 3], "d": d, "f": f, "b": b, "n": chord(key, scale, d, 1, f)[0]})
    return out

def play_songs():
    out = []
    for sl, t, by, k, sc, bpm, cnt, level, lines in PLAY_SONGS:
        out.append({"slug": sl, "title": t, "by": by, "key": NOTE.index(k), "keyName": k, "scale": sc.lower(), "scaleName": sc,
                    "bpm": bpm, "count": cnt, "level": level, "chords": False, "artist": "",
                    "lines": [play_line(l, k, sc) for l in lines if l]})
    loops = [(t, artist, k, sc, part, BOOK_BPM[t], 4, simple * (16 // len(simple)))
             for t, artist, k, sc, _note, part, simple, _fuller, _what in SONGS]
    for t, artist, k, sc, part, bpm, beats, loop in loops + PLAY_LOOPS:
        out.append({"slug": slug(t), "title": t, "by": f"{artist}. {part}, chords only", "key": NOTE.index(k), "keyName": k,
                    "scale": sc.lower(), "scaleName": sc, "bpm": bpm, "count": 4, "level": "", "chords": True, "artist": artist,
                    "lines": [[{"t": LEFT[d - 1][4], "d": d, "f": False, "b": beats, "n": chord(k, sc, d)[0]} for d in loop[i:i + 4]]
                              for i in range(0, len(loop), 4)]})
    for s in out:
        seen = []
        for l in s["lines"]:
            for g in l:
                if g.get("d") and g["n"] not in seen: seen.append(g["n"])
        s["used"] = " ".join(seen)
    return out

PLAY_CSS = """
.bar div,main{max-width:1180px}
.head{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 18px;padding:22px 0 14px}
.head h1{font-size:26px}
.head p{margin:0;color:var(--text-dim);font-size:16px}
.pl{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:28px;align-items:start}
.fit{width:min(100%,max(300px,calc((100vh - 262px)*4/3)));margin:0 auto}
#stage{display:flex;flex-direction:column}
#stage .t{align-items:center;gap:10px;padding:4px 6px 4px 10px}
#stage .t b{color:var(--text);font-weight:700;font-size:13px;margin-right:10px}
#stage .t>span:first-child{min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.tb{display:flex;gap:6px;flex:none}
.tb button{font:700 12px var(--mono);padding:5px 10px;min-height:28px;background:var(--surface-2);color:var(--text);border:1px solid var(--line-dim);border-radius:0;cursor:pointer}
.tb button:hover{border-color:var(--line)}
#go2{display:none}
.box{position:relative;container-type:inline-size;width:100%}
.pic{position:relative;aspect-ratio:4/3;background:var(--inset);overflow:hidden}
.pic iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.ov{position:absolute;inset:0}
#prog{position:absolute;left:0;right:0;top:0;height:4px;background:rgba(7,11,46,.6)}
#prog i{display:block;height:100%;width:0;background:var(--func);transition:width .25s cubic-bezier(.2,.8,.2,1)}
#tally{position:absolute;left:50%;transform:translateX(-50%);top:calc(4px + 1.2cqw);font:700 clamp(11px,1.5cqw,15px) var(--mono);color:var(--text);background:rgba(7,11,46,.9);border:1px solid var(--line-dim);padding:.3cqw 1cqw;white-space:nowrap;font-variant-numeric:tabular-nums}
#tally:empty{display:none}
#count{position:absolute;left:0;right:0;top:26%;text-align:center;font:700 18cqw/1 var(--mono);color:var(--warn);text-shadow:.5cqw .5cqw 0 #000}
#count.txt{font-size:8cqw;top:34%}
.ly{position:absolute;left:0;right:0;bottom:0;padding:7cqw 21cqw 2.4cqw;text-align:center;background:linear-gradient(rgba(7,11,46,0),rgba(7,11,46,.9) 42%)}
#ly1{display:flex;flex-wrap:wrap;justify-content:center;align-items:flex-end;font-weight:700;font-size:clamp(18px,3.3cqw,40px);line-height:1.2;color:var(--text);text-shadow:0 2px 0 #000,0 0 12px #000}
#ly2{font-size:clamp(13px,2cqw,22px);color:#d3dafc;margin-top:.9cqw;min-height:1.4em;text-shadow:0 1px 0 #000;white-space:pre-wrap}
.seg{display:inline-flex;flex-direction:column;align-items:flex-start;white-space:pre-wrap;max-width:100%}
.seg i{font:700 clamp(12px,2.1cqw,24px)/1.4 var(--mono);font-style:normal;color:var(--accent-2);background:rgba(7,11,46,.9);border:1px solid var(--accent-2);padding:0 .7cqw;margin-bottom:.4cqw;text-shadow:none}
.seg i.no{visibility:hidden}
.seg>span{background:linear-gradient(var(--accent),var(--accent)) no-repeat 0 100%/0 .1em;padding-bottom:.12em}
.seg.cur i{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}
.seg.cur>span{background-size:100% .1em}
.seg.fill>span{animation:fill var(--dur,1s) linear both}
@keyframes fill{from{background-size:0 .1em} to{background-size:100% .1em}}
.seg.hit i{background:var(--func);border-color:var(--func);color:#12200a}
.seg.miss i{background:rgba(7,11,46,.9);border:1px dashed var(--text-dim);color:var(--text-dim)}
.seg.miss>span{color:#c2cbf5}
.ly.chords .seg{align-items:center;padding:0 2.2cqw}
.ly.chords .seg i{font-size:clamp(16px,3.4cqw,40px)}
.ly.chords .seg>span{font-size:clamp(12px,1.9cqw,20px);font-weight:400}
.hands{position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:space-between;align-items:flex-end;padding:0 1.6cqw 1.8cqw;pointer-events:none}
.hint{width:17.5cqw;background:rgba(7,11,46,.92);border:2px solid var(--accent);display:flex;flex-direction:column;align-items:center;text-align:center;padding-bottom:1cqw}
.hint:empty{visibility:hidden}
.hint.r{border-color:var(--func)}
.hint small{align-self:stretch;font:700 clamp(10px,1.25cqw,13px)/1.7 var(--mono);letter-spacing:.5px;text-transform:uppercase;background:var(--accent);color:var(--accent-ink);margin-bottom:.9cqw}
.hint.r small{background:var(--func);color:#12200a}
.hint .hand{width:clamp(34px,7.6cqw,88px);height:auto;margin:0;flex:none}
.hint b{display:block;font:700 clamp(18px,3.6cqw,44px)/1.1 var(--mono);margin-top:.4cqw;white-space:nowrap}
.hint b.sm{font-size:clamp(13px,2.2cqw,26px);line-height:1.5}
.hint span{display:block;font-size:clamp(11px,1.55cqw,17px);line-height:1.25;color:var(--text);padding:0 .6cqw}
.hint em{display:block;font:700 clamp(11px,1.5cqw,16px) var(--mono);font-style:normal;color:var(--accent-2);margin-top:.5cqw}
.hint.r.ok{box-shadow:.7cqw .7cqw 0 var(--func)} .hint.r.ok b{color:var(--func)}
.panel{position:absolute;left:50%;top:42%;transform:translate(-50%,-50%);width:min(88cqw,540px);background:rgba(7,11,46,.96);border:2px solid var(--line-dim);box-shadow:8px 8px 0 var(--surface);padding:20px 22px 18px}
.panel[hidden]{display:none}
.panel h2{margin:0 0 10px;font-size:19px;color:var(--text)}
.panel ol{margin:0 0 14px;padding-left:22px} .panel li{margin-bottom:5px}
.panel p{margin:0 0 14px}
.panel .l{color:var(--accent-2)} .panel .r{color:var(--func)}
.panel .row{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:12px}
.panel .small{margin:0}
.box[data-panel=end] .ly,.box[data-panel=end] .hands,.box[data-panel=end] #tally,.box[data-panel=status] .hands,.box[data-panel=error] .hands,.box[data-panel=status] .ly,.box[data-panel=error] .ly{visibility:hidden}
button.btn{cursor:pointer;border-radius:0;font:700 15px var(--mono);min-height:44px}
button.btn:disabled{opacity:.45;cursor:default}
.ctl{display:flex;flex-wrap:wrap;gap:10px 12px;align-items:center;margin:22px auto 0}
.ctl select{font:700 14px var(--mono);min-height:44px;padding:8px 8px;background:var(--surface-2);color:var(--text);border:2px solid var(--line-dim);border-radius:0;min-width:0;max-width:100%}
.ctl select:focus-visible{outline:2px solid var(--func);outline-offset:3px}
@media (hover:hover) and (pointer:fine){ .ctl{gap:8px;margin-top:16px} .ctl .btn{min-height:32px;font-size:13px;padding:5px 12px;border-width:1px} .ctl .btn.go{box-shadow:3px 3px 0 var(--accent-sh)} .ctl select{min-height:32px;font-size:13px;padding:4px 6px;border-width:1px} }
.btn[aria-pressed=true]{background:var(--text);border-color:var(--text);color:var(--bg)}
.modes,.speed{display:flex;align-items:center;gap:0}
.modes .btn+.btn{margin-left:-2px}
.speed .btn{padding:8px 14px} .speed output{font:14px var(--mono);color:var(--text-dim);min-width:15ch;text-align:center;font-variant-numeric:tabular-nums}
body:not(.live) .modes,body:not(.timed) .speed,#camsel[hidden],body.intro #go,body.intro #cambtn{display:none}
#hint{font-size:15px;color:var(--text-dim);margin:14px 0 0;max-width:60ch}
.keys{font-size:14px;color:var(--text-dim);margin:6px 0 0}
.keys kbd{font:700 12px var(--mono);color:var(--text);border:1px solid var(--line-dim);padding:1px 5px}
@media (hover:none){.keys{display:none}}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.lib{position:sticky;top:14px;max-height:calc(100vh - 28px);overflow:auto;border:1px solid var(--line-faint);background:var(--bg-d);scrollbar-color:var(--line-dim) var(--bg-d)}
.lib h2{font-size:13px;margin:0;padding:10px 14px;color:var(--text-dim);border-bottom:1px solid var(--line-faint);position:sticky;top:0;background:var(--bg-d);z-index:1}
.sg{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:center;padding:11px 14px;border-bottom:1px solid var(--line-faint);color:var(--text);text-decoration:none}
.sg b{font:700 14px/1.3 var(--mono)} .sg span{grid-column:1;font-size:13px;color:var(--text-dim)}
.sg em{grid-row:1/3;grid-column:2;font:12px var(--mono);font-style:normal;color:var(--func);text-align:right;max-width:9ch}
.sg:hover{background:var(--surface)}
.sg[aria-current]{background:var(--surface);box-shadow:inset 0 0 0 2px var(--accent)}
.sg:focus-visible{outline:2px solid var(--func);outline-offset:-2px}
.lib p{font-size:13px;color:var(--text-dim);margin:0;padding:10px 14px}
#stage:fullscreen,#stage.full{position:fixed;inset:0;z-index:99;width:100vw;height:100vh;height:100dvh;border:0;box-shadow:none;background:var(--bg);align-items:center}
#stage:fullscreen .t,#stage.full .t{align-self:stretch}
#stage:fullscreen .box,#stage.full .box{width:min(100vw,calc((100vh - 42px)*4/3));width:min(100vw,calc((100dvh - 42px)*4/3))}
#stage:fullscreen #go2,#stage.full #go2{display:inline-block}
@media (max-width:900px){
  .pl{grid-template-columns:1fr} .lib{position:static;max-height:none}
  .fit{width:min(100%,max(300px,calc((100vh - 120px)*4/3)))}
}
/* tall narrow screens: the hand cards leave the picture and sit in a band under it */
@media (orientation:portrait) and (max-width:820px){
  main{padding-left:12px;padding-right:12px}
  .head{padding:16px 0 10px} .head p{font-size:15px}
  .fit{width:100%}
  .ly{padding:9cqw 3cqw 2.6cqw}
  #ly1{font-size:max(19px,5.4cqw)} #ly2{font-size:max(14px,3.6cqw)}
  .seg i{font-size:max(13px,3.6cqw)}
  .ly.chords .seg i{font-size:max(18px,6cqw)} .ly.chords .seg>span{font-size:max(12px,3cqw)}
  .hands{position:static;display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:8px;background:var(--bg-d)}
  .hint{width:auto;display:grid;grid-template-columns:auto minmax(0,1fr);align-items:center;text-align:left;column-gap:10px;padding:0 8px 8px}
  .hint small{grid-column:1/3;margin:0 -8px 8px;font-size:12px;text-align:center}
  .hint .hand{width:max(44px,13cqw)}
  .hint b{font-size:max(24px,7.4cqw);margin:0} .hint b.sm{font-size:max(17px,5cqw)}
  .hint span{font-size:max(13px,3.5cqw);padding:0} .hint em{font-size:max(13px,3.5cqw)}
  .hint.r.ok{box-shadow:4px 4px 0 var(--func)}
  .panel{left:0;top:0;transform:none;width:100%;height:100%;border:0;box-shadow:none;padding:12px 14px;display:flex;flex-direction:column;justify-content:center;font-size:14px;overflow:auto}
  .panel h2{font-size:16px;margin-bottom:6px} .panel ol{margin-bottom:8px;padding-left:20px} .panel li{margin-bottom:2px} .panel p{margin-bottom:8px}
  .panel .row{gap:8px;margin-bottom:8px} .panel .btn{padding:8px 12px;font-size:14px} .panel .small{font-size:12px}
  .box[data-panel=intro] .ly{visibility:hidden}
  .ctl{margin-top:16px} .ctl>.btn{flex:1 1 40%}
}
@media (prefers-reduced-motion:reduce){.seg.fill>span{animation:none;background-size:100% .1em} #prog i{transition:none}}
"""

PLAY_JS = r"""
const SONGS = __SONGS__, SHAPES = __SHAPES__, HOW = __HOW__;
const $ = id => document.getElementById(id);
const inst = $('inst'), stage = $('stage'), box = $('box');
let song = null, si = 0, segs = [], lines = [], pos = 0, mode = 'wait', running = false, timer = 0, held = null, rate = 1, shown = -2;
let cam = 'off', sound = true, sndOn = false, panel = '', again = false;
let store = {}; try { store = JSON.parse(localStorage.getItem('hc-play') || '{}') || {}; } catch (e){}
const keep = () => { try { localStorage.setItem('hc-play', JSON.stringify({ song:song.slug, mode, rate, sound, preset:$('preset').value })); } catch (e){} };

const live = () => cam === 'on';
const api = () => { try { return inst.contentWindow.HC || null; } catch (e){ return null; } };
const post = m => { try { inst.contentWindow.postMessage(m, location.origin); } catch (e){} };
const sameChord = (g, m) => !!m && m.deg === g.d - 1 && !!m.flip === !!g.f;
const beatMs = () => 60000 / (song.bpm * rate);
const pic = (id, tilt) => '<svg class="hand" viewBox="0 0 60 72" aria-hidden="true"><use href="#' + id + '"' + (tilt ? ' transform="rotate(24 30 62)"' : '') + '/></svg>';
const soundSet = on => { const h = api(); if (h) h.sound(on); };

// what lies in the middle of the picture: the start card, camera progress, a camera problem, or the end of the song
function setPanel(kind, text){
  panel = kind; box.dataset.panel = kind; document.body.classList.toggle('intro', kind === 'intro');
  const p = $('panel'); p.hidden = !kind; if (!kind){ p.textContent = ''; return; }
  const nxt = SONGS[(si + 1) % SONGS.length];
  if (kind === 'intro') p.innerHTML = '<h2>How it works</h2><ol><li><b class="l">Left hand</b> copies the pink shape. That picks the chord.</li>' +
    '<li><b class="r">Right hand</b> raises a finger. That plays it.</li><li>The words move on when the chord is right.</li></ol>' +
    '<div class="row"><button class="btn go" type="button" data-do="cam">Use my camera</button><button class="btn" type="button" data-do="watch" id="watch">Watch the demo</button></div>' +
    '<p class="small">Hand tracking runs in your browser. The picture stays on your device.</p>';
  if (kind === 'status') p.innerHTML = '<h2></h2><p class="small">Stand back until both hands are in the picture.</p>';
  if (kind === 'error') p.innerHTML = '<h2>The camera did not start</h2><p></p><div class="row"><button class="btn go" type="button" data-do="cam">Try again</button>' +
    '<button class="btn" type="button" data-do="demo">Back to the demo</button></div>';
  if (kind === 'end') p.innerHTML = '<h2></h2><p></p><div class="row">' +
    (live() ? '<button class="btn go" type="button" data-do="again">Play again</button>' : '<button class="btn go" type="button" data-do="cam">Use my camera</button><button class="btn" type="button" data-do="watch">Watch again</button>') +
    '<a class="btn" data-do="next" href="play.html?song=' + nxt.slug + '"></a></div><p class="small"><a href="./#install">Get Hand Chords for Ableton Live</a></p>';
  if (kind === 'status') p.querySelector('h2').textContent = text;
  if (kind === 'error') p.querySelector('p').textContent = text;
  if (kind === 'end'){
    const n = segs.filter(g => g.mark === 'hit').length;
    p.querySelector('h2').textContent = 'The end';
    p.querySelector('p').textContent = !live() ? 'That was ' + song.title + '. Now play it yourself.'
      : mode === 'time' ? 'You caught ' + n + ' of ' + segs.length + ' chords.' : 'You played it through.';
    p.querySelector('[data-do=next]').textContent = 'Next: ' + nxt.title;
  }
}

// the line being sung: chord names over the words, one span per chord
function drawLine(li){
  const el = $('ly1'); el.textContent = '';
  if (li < 0) return;
  lines[li].forEach(g => {
    const s = document.createElement('span'), c = document.createElement('i'), w = document.createElement('span');
    s.className = 'seg'; c.textContent = g.d ? g.n : ' '; if (!g.d) c.className = 'no';
    w.textContent = g.t; s.append(c, w); el.append(s); g.el = s;
  });
}

function show(){
  const g = segs[pos], li = g ? g.li : -1;
  if (li !== shown){
    shown = li; drawLine(li);
    const nl = li >= 0 && lines[li + 1];
    $('ly2').textContent = nl ? (song.chords ? nl.map(x => x.n).join('    ') : nl.map(x => x.t).join('')) : '';
  }
  segs.forEach((x, k) => {
    if (x.li !== li || !x.el) return;
    if (k === pos && x.dur) x.el.style.setProperty('--dur', x.dur + 'ms');
    x.el.className = 'seg' + (k === pos ? ' cur' + (running ? ' fill' : '') : '') + (x.mark ? ' ' + x.mark : '');
  });
  const nx = segs[pos + 1];
  $('hl').innerHTML = g ? '<small>Left hand</small>' + pic('L' + g.d, g.f) + '<div class="tx"><b>' + g.n + '</b><span>' + HOW[g.d - 1] + (g.f ? ', tilted' : '') + '</span>' +
    (nx ? '<em>then ' + nx.n + '</em>' : '') + '</div>' : '';
  $('hr').className = 'hint r' + (g && sameChord(g, held) && !again ? ' ok' : '');
  $('hr').innerHTML = g ? '<small>Right hand</small>' + pic('R1') + '<div class="tx"><b' + (held ? '>' + held.name : ' class="sm">1 finger') + '</b><span>' +
    (again ? 'close it, then play again' : held ? 'playing' : 'raise it to play') + '</span></div>' : '';
  $('prog').firstElementChild.style.width = (segs.length ? Math.min(1, pos / segs.length) * 100 : 0) + '%';
  $('tally').textContent = !g || panel === 'intro' ? '' : live() && mode === 'time' ? (running ? 'caught ' + segs.filter(x => x.mark === 'hit').length + ' of ' + segs.length : '')
    : 'chord ' + (pos + 1) + ' of ' + segs.length;
  if (g && live() && mode === 'wait') $('say').textContent = 'Next: ' + g.n + ', ' + HOW[g.d - 1] + (g.f ? ', tilted' : '');

  const label = running ? 'Stop' : live() ? (mode === 'wait' ? 'Start over' : 'Play') : 'Watch the demo';
  [$('go'), $('go2')].forEach(b => { b.textContent = label; b.disabled = live() && mode === 'wait' && pos === 0; });
  $('go').classList.toggle('go', live());
  $('cambtn').classList.toggle('go', !live());
  $('cambtn').textContent = cam === 'on' ? 'Camera off' : cam === 'starting' ? 'Starting…' : 'Use my camera';
  $('cambtn').disabled = cam === 'starting';
  $('bpm').textContent = Math.round(rate * 100) + '% · ' + Math.round(song.bpm * rate) + ' bpm';
  $('hint').textContent = !live() ? 'Drawn hands show how the song goes. Use your camera to play it yourself.'
    : mode === 'wait' ? 'Copy the pink shape with your left hand, then raise a finger of your right hand. The words wait for you.'
    : 'Press Play and keep up with the words. The chords you catch fill in green.';
}

function stop(){
  clearTimeout(timer); running = false; $('count').textContent = '';
  if (!live()) post({ hc:'shape', l:'', r:'', tilt:0 });
}
function rewind(){ stop(); segs.forEach(g => { g.mark = ''; g.dur = 0; }); pos = 0; again = false; if (panel === 'end') setPanel(''); show(); }
function finish(){ stop(); pos = segs.length; setPanel('end'); show(); }

function enter(k, at){
  if (k >= segs.length){ finish(); return; }
  pos = k; const g = segs[k];
  g.dur = g.b * beatMs();
  if (!live()) post({ hc:'shape', l:SHAPES[g.d - 1], r:'I', tilt: g.f ? 42 : 0 });
  else if (sameChord(g, held)) g.mark = 'hit';
  show();
  const end = at + g.dur;
  timer = setTimeout(() => { g.mark = !live() || g.mark === 'hit' ? 'hit' : 'miss'; enter(k + 1, end); }, Math.max(0, end - performance.now()));
}

function play(){
  rewind(); if (panel) setPanel(''); running = true;
  if (sound) soundSet(true);
  let n = song.count * (live() ? 2 : 1);                 // with the camera on there is a bar to get into position first
  const c = $('count');
  const tick = () => {
    if (n > song.count){ c.className = 'txt'; c.textContent = 'Get ready'; }
    else if (n > 0){ c.className = ''; c.textContent = n; }
    else { c.textContent = ''; enter(0, performance.now()); return; }
    n--; timer = setTimeout(tick, beatMs());
  };
  show(); tick();
}

function load(i){
  stop(); si = i; song = SONGS[i]; pos = 0; shown = -2; again = false;
  lines = song.lines.map(l => l.map(g => Object.assign({ mark:'', dur:0 }, g)));
  segs = []; lines.forEach((l, li) => l.forEach(g => { g.li = li; if (g.d) segs.push(g); }));
  $('stitle').textContent = song.title;
  $('smeta').textContent = song.keyName + ' ' + song.scaleName.toLowerCase();
  $('by').textContent = song.by + '.';
  $('ly').classList.toggle('chords', song.chords);
  document.querySelectorAll('.sg').forEach((a, k) => { if (k === i) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  post({ hc:'set', key:song.key, scale:song.scale });
  if (panel === 'end') setPanel('');
  show();
}

function setMode(m){
  mode = m; rewind();
  $('mwait').setAttribute('aria-pressed', m === 'wait'); $('mtime').setAttribute('aria-pressed', m === 'time');
  document.body.classList.toggle('live', live());
  document.body.classList.toggle('timed', !live() || m === 'time');
  show();
}

function camera(on){
  const h = api(); if (!h) return;
  stop();
  if (on){ cam = 'starting'; if (sound) soundSet(true); h.camera(true); show(); }
  else h.camera(false);
}

const isFull = () => !!document.fullscreenElement || stage.classList.contains('full');
function full(on){
  if (on){
    const p = stage.requestFullscreen ? stage.requestFullscreen() : null;
    if (p && p.catch) p.catch(() => stage.classList.add('full')); else if (!p) stage.classList.add('full');
  } else { if (document.fullscreenElement) document.exitFullscreen(); stage.classList.remove('full'); }
  setTimeout(() => { $('fs').textContent = isFull() ? 'Exit full screen' : 'Full screen'; }, 60);
}
document.addEventListener('fullscreenchange', () => { $('fs').textContent = isFull() ? 'Exit full screen' : 'Full screen'; });

let isReady = false;
function ready(){
  if (isReady || !api()) return; isReady = true;
  post({ hc:'set', key:song.key, scale:song.scale });
  try { $('preset').innerHTML = inst.contentDocument.getElementById('preset').innerHTML; } catch (err){}
  if (store.preset){ $('preset').value = store.preset; if ($('preset').value === store.preset) api().preset(store.preset); else $('preset').value = 'pad'; }
}
window.addEventListener('message', e => {
  const m = e.data;
  if (e.origin !== location.origin || e.source !== inst.contentWindow || !m) return;
  if (m.hc === 'ready') ready();
  if (m.hc === 'sound'){ sndOn = !!m.on; show(); }
  if (m.hc === 'cams'){
    const s = $('camsel'); s.textContent = '';
    m.list.forEach(c => s.add(new Option(c.label, c.id, false, c.id === m.cur)));
    s.hidden = m.list.length < 2;
  }
  if (m.hc === 'status'){
    if (m.state === 'camera'){ cam = 'starting'; setPanel('status', 'Starting the camera. Allow it when the browser asks.'); }
    if (m.state === 'tracking') setPanel('status', 'Loading hand tracking…');
    if (m.state === 'error'){ cam = 'off'; $('camsel').hidden = true; setMode(mode); setPanel('error', m.text); }
    if (m.state === 'demo'){ cam = 'off'; held = null; $('camsel').hidden = true; setPanel(''); setMode(mode); }
    show();
  }
  if (m.hc === 'live'){ cam = 'on'; held = null; setPanel(''); setMode(mode); }
  if (m.hc === 'chord'){
    held = m.deg === null ? null : m;
    if (!held) again = false;
    const g = segs[pos];
    if (live() && g && sameChord(g, held) && !again){
      if (mode === 'wait'){
        g.mark = 'hit'; pos++;
        if (pos >= segs.length){ finish(); return; }
        again = sameChord(segs[pos], held);
      } else if (running) g.mark = 'hit';
    }
    show();
  }
});

$('panel').addEventListener('click', e => {
  const b = e.target.closest('[data-do]'); if (!b) return;
  const d = b.dataset.do;
  if (d === 'next'){ e.preventDefault(); pick((si + 1) % SONGS.length); }
  if (d === 'cam') camera(true);
  if (d === 'demo') camera(false);
  if (d === 'watch' || d === 'again') play();
});
function pick(i){
  load(i); keep();
  history.replaceState(null, '', 'play.html?song=' + song.slug);
  stage.scrollIntoView({ block:'nearest', behavior:'smooth' });
}
document.querySelectorAll('.sg').forEach((a, i) => a.addEventListener('click', e => { e.preventDefault(); pick(i); }));
const go = () => { if (running || (live() && mode === 'wait')) rewind(); else play(); };
$('go').addEventListener('click', go); $('go2').addEventListener('click', go);
$('cambtn').addEventListener('click', () => camera(cam !== 'on'));
$('camsel').addEventListener('change', () => { const h = api(); if (h) h.cam($('camsel').value); });
$('preset').addEventListener('change', () => { const h = api(); if (h) h.preset($('preset').value); keep(); });
$('mwait').addEventListener('click', () => { setMode('wait'); keep(); });
$('mtime').addEventListener('click', () => { setMode('time'); keep(); });
const speed = d => { rate = Math.min(1.2, Math.max(0.5, Math.round((rate + d) * 10) / 10)); show(); keep(); };
$('slow').addEventListener('click', () => speed(-0.1)); $('fast').addEventListener('click', () => speed(0.1));
$('fs').addEventListener('click', () => full(!isFull()));
document.addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|SELECT|TEXTAREA|BUTTON|A)$/.test(e.target.tagName)) return;
  if (e.code === 'Space'){ e.preventDefault(); go(); }
  else if (e.key === 'r' || e.key === 'R') rewind();
  else if (e.key === 'f' || e.key === 'F') full(!isFull());
  else if (e.key === 'Escape' && stage.classList.contains('full')) full(false);
});

if (store.mode === 'time') mode = 'time';
if (store.rate >= 0.5 && store.rate <= 1.2) rate = store.rate;
const asked = new URLSearchParams(location.search).get('song');
let first = SONGS.findIndex(s => s.slug === asked);
if (first < 0) first = Math.max(0, SONGS.findIndex(s => s.slug === store.song));
load(first); setMode(mode); setPanel('intro'); show(); ready();
"""

def play():
    defs = "".join(f'<symbol id="L{d}" viewBox="0 0 60 72">{hand(*LEFT[d-1][0], "L", None)}</symbol>' for d in range(1, 8))
    defs += f'<symbol id="R1" viewBox="0 0 60 72">{hand(0,1,0,0,0, "R", None)}</symbol>'
    defs = f'<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>{defs}</defs></svg>'
    songs = play_songs()
    shapes = ["".join(c for c, v in zip("TIMRP", r[0]) if v) for r in LEFT]
    js = (PLAY_JS.replace("__SONGS__", json.dumps(songs, separators=(",", ":")))
                 .replace("__SHAPES__", json.dumps(shapes)).replace("__HOW__", json.dumps([r[4] for r in LEFT])))
    def row(s):
        return (f'<a class="sg" href="play.html?song={s["slug"]}"><b>{s["title"]}</b>'
                f'<span>{s["artist"] + " · " if s["chords"] else ""}{s["keyName"]} {s["scaleName"].lower()} · {s["bpm"]} bpm · {s["used"]}</span><em>{s["level"]}</em></a>')
    lib = ('<h2>With words</h2>' + "".join(row(s) for s in songs if not s["chords"]) +
           '<h2>Chords only</h2>' + "".join(row(s) for s in songs if s["chords"]) +
           '<p>Most chords-only songs are written out bar by bar in the <a href="songs.html">songbook</a>.</p>')
    title = "Hand Chords karaoke: words and hand shapes over your camera"
    desc = "Sing and play with Hand Chords in your browser. The words and the hand shapes are shown over your camera picture and move on when you play the right chord."
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{META(title, desc, "play.html")}
<style>{CSS}{PLAY_CSS}</style></head><body>
{BAR('play')}
{defs}
<main>
<div class="head"><h1>Karaoke</h1><p>Sing ten old songs, or play along to eleven newer ones, with the chords in your hands.</p></div>
<div class="pl">
<section aria-label="Stage">
<div class="fit">
<div class="frame" id="stage">
<div class="t"><span><b id="stitle"></b><span id="smeta"></span></span><span class="tb"><button id="go2" type="button">Play</button><button id="fs" type="button">Full screen</button></span></div>
<div class="box" id="box">
<div class="pic">
<iframe id="inst" src="demo.html?demo&amp;ext&amp;bare" allow="camera" tabindex="-1" title="The camera picture with your hands outlined"></iframe>
<div class="ov">
<div id="prog"><i></i></div>
<div id="tally"></div>
<div id="count" aria-hidden="true"></div>
<div class="ly" id="ly"><div id="ly1"></div><div id="ly2"></div></div>
<div class="panel" id="panel" hidden></div>
</div>
</div>
<div class="hands"><div class="hint l" id="hl"></div><div class="hint r" id="hr"></div></div>
</div>
</div>
</div>
<div class="ctl">
<button class="btn" id="go" type="button">Watch the demo</button>
<button class="btn go" id="cambtn" type="button">Use my camera</button>
<select id="camsel" aria-label="Camera" hidden></select>
<div class="modes" role="group" aria-label="How the song moves on"><button class="btn" id="mwait" type="button" aria-pressed="true">Wait for me</button><button class="btn" id="mtime" type="button" aria-pressed="false">In time</button></div>
<div class="speed" role="group" aria-label="Speed"><button class="btn" id="slow" type="button" aria-label="Slower">-</button><output id="bpm"></output><button class="btn" id="fast" type="button" aria-label="Faster">+</button></div>
<select id="preset" aria-label="Sound"><option value="pad">Pad</option></select>
</div>
<p id="hint"></p>
<p class="keys"><kbd>Space</kbd> plays and stops, <kbd>R</kbd> starts over, <kbd>F</kbd> is full screen.</p>
<p class="small" id="by" style="margin-top:14px"></p>
<p class="sr" id="say" aria-live="polite"></p>
</section>
<aside class="lib" aria-label="Songs">{lib}</aside>
</div>
{FOOT}
</main>
<script>{js}</script>
</body></html>"""

# ------------------------------------------------------------------ favicon and share image
_HAND_FILL = "<style>.hl{fill:#ff4fb8}.hr{fill:#b4f23d}.ho{fill:#3a4699}.hp{fill:#27328a}</style>"
FAVICON = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72">{_HAND_FILL}'
           f'<rect width="72" height="72" fill="#070b2e"/><g transform="translate(6,1)">{hand(0,1,0,0,1, "L", None)}</g></svg>\n')

def social():
    """1280 x 640 picture for link previews and the top of the README. Captured to docs/img/social.png."""
    lc = "".join(f'<div class="g">{hand(*r[0], "L", 64)}<b>{r[1]}</b></div>' for r in LEFT)
    rc = "".join(f'<div class="g">{hand(*r[0], "R", 64)}<b>{r[1]}</b></div>' for r in RIGHT[1:5])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Hand Chords</title>
<style>{CSS}
html,body{{width:1280px;height:640px;overflow:hidden}}
body{{padding:54px 64px 0;display:flex;flex-direction:column}}
.mark{{font-size:26px}}
h1{{font-size:104px;letter-spacing:1px;margin-top:38px}}
p{{font-size:31px;line-height:1.3;color:#dfe4ff;max-width:25em;margin:22px 0 0}}
.rowz{{display:grid;grid-template-columns:7fr 4fr;margin-top:auto;margin-bottom:54px}}
.rowz>div{{display:grid;gap:10px}} .l{{grid-template-columns:repeat(7,1fr);padding-right:22px}}
.r{{grid-template-columns:repeat(4,1fr);padding-left:22px;border-left:2px dashed var(--line-dim)}}
.g{{padding:14px 2px 10px}} .l .g{{border-color:#5a2c78}} .r .g{{border-color:#3f5a3a}} .g b{{font-size:15px;white-space:nowrap}}
.r .g b{{font-size:13px}}
</style></head><body>
<span class="mark">LOWK <i>hands</i></span>
<h1>Hand Chords</h1>
<p>Play chords in Ableton Live with your hands. The left hand picks the chord, the right hand plays it.</p>
<div class="rowz"><div class="l">{lc}</div><div class="r">{rc}</div></div>
</body></html>"""

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/site", exist_ok=True)
    open(f"{ROOT}/site/index.html", "w").write(SITE)
    open(f"{ROOT}/site/tutorial.html", "w").write(tutorial(IMG_WEB))
    open(f"{ROOT}/docs/tutorial.print.html", "w").write(tutorial(IMG_PRINT))
    open(f"{ROOT}/site/songs.html", "w").write(songbook(False))
    open(f"{ROOT}/docs/songbook.print.html", "w").write(songbook(True))
    open(f"{ROOT}/site/play.html", "w").write(play())
    open(f"{ROOT}/site/favicon.svg", "w").write(FAVICON)
    open(f"{ROOT}/docs/social.print.html", "w").write(social())
    shutil.copyfile(f"{ROOT}/device/handchords.html", f"{ROOT}/site/demo.html")
    print("ok")
