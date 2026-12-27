#!/usr/bin/env python3
"""Takes the pictures in docs/img with headless Chrome. Run docs/make_docs.py first.

  device.png, float.png   the instrument with drawn hands (?demo&step=N), at the device and window sizes
  play.png                the karaoke page while the drawn hands play a song
  social.png              1280 x 640 link preview and README banner, from docs/social.print.html

Needs Google Chrome and Pillow. The canvas is only captured when the page sits in a frame of the
exact size, so each page is loaded through a small wrapper served from site/ and the picture cropped.
"""
import os, subprocess, tempfile, threading, functools, http.server, urllib.parse
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PORT = 8766
WRAP = """<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#070b2e;overflow:hidden}iframe{border:0;display:block}</style>
<script>const q=new URLSearchParams(location.search);
document.write('<iframe id="f" width="'+q.get('w')+'" height="'+q.get('h')+'" src="'+q.get('u')+'"></iframe>');
if(q.get('play'))document.getElementById('f').addEventListener('load',()=>setTimeout(()=>{const d=document.getElementById('f').contentDocument;
d.getElementById('song').value=q.get('play');d.getElementById('song').dispatchEvent(new Event('change'));d.getElementById('go').click()},600));</script>"""

def chrome(url, out, size, ms):
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=2", "--user-data-dir=" + prof,
                        "--window-size=%d,%d" % size, "--virtual-time-budget=%d" % ms, "--screenshot=" + out, url],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def framed(name, w, h, page, ms=5000, play=None):
    q = {"w": w, "h": h, "u": page}
    if play is not None: q["play"] = play
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "raw.png")
        chrome("http://127.0.0.1:%d/_wrap.html?%s" % (PORT, urllib.parse.urlencode(q)), raw, (w + 200, h + 200), ms)
        Image.open(raw).convert("RGB").crop((0, 0, w * 2, h * 2)).save(f"{ROOT}/docs/img/{name}", optimize=True)
    print("wrote docs/img/" + name)

wrap = f"{ROOT}/site/_wrap.html"
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
handler = functools.partial(Quiet, directory=f"{ROOT}/site")
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
open(wrap, "w").write(WRAP)
try:
    framed("device.png", 420, 169, "demo.html?demo&step=1")            # G, V
    framed("float.png", 480, 394, "demo.html?demo&step=6")             # Am7 in the floating layout
    framed("play.png", 1200, 760, "play.html", ms=14500, play=5)       # Greensleeves, a few bars in
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "raw.png")
        chrome("file://" + urllib.parse.quote(f"{ROOT}/docs/social.print.html"), raw, (1280, 640), 1000)
        Image.open(raw).convert("RGB").resize((1280, 640), Image.LANCZOS).save(f"{ROOT}/docs/img/social.png", optimize=True)
    print("wrote docs/img/social.png")
finally:
    os.remove(wrap); srv.shutdown()
