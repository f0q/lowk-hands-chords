#!/usr/bin/env python3
"""Builds 'Hand Chords.amxd' (unfrozen Max MIDI Effect) next to this script.

The browser view (jweb) is NOT part of the saved patch. It is created by
thispatcher scripting when the user presses Start (inside the device) or Float
(in a small always-on-top window) and deleted on Stop, so loading the device or
a Live set never starts the embedded browser or the camera.
"""
import json, struct, os, sys, urllib.parse

here = os.path.dirname(os.path.abspath(__file__))
HELP_URL = "https://hchords.lowk.cc/tutorial.html"
# Last resort only: absolute location on the author's Mac. The portable ways come first:
# "readfile handchords.html" (Max search path), then the device's own folder asked from thispatcher.
dev_dir = sys.argv[1] if len(sys.argv) > 1 else "/Users/jams/Music/Ableton/User Library/HandChords"
fallback = "file://" + urllib.parse.quote(dev_dir + "/handchords.html")

BTN_W, WEB_X, WEB_W, H = 56, 64, 420, 169
FW, FH = 480, 394                      # floating window: 480x360 picture + 34 px control bar
rgb = lambda h, a=1.0: [int(h[i:i+2], 16)/255 for i in (1, 3, 5)] + [a]
BG, SURF, LINE, TEXT, DIM, PINK = "#070b2e", "#1a2374", "#5566c4", "#f3f5ff", "#aab6ee", "#ff4fb8"

def make(boxes, lines):
    def add(i, **kw):
        kw["id"] = "obj-%d" % i
        boxes.append({"box": kw})
    def obj(i, text, nin, outs, x, y, w=110, **kw):
        add(i, maxclass="newobj", text=text, numinlets=nin, numoutlets=len(outs), outlettype=outs,
            patching_rect=[x, y, w, 22], **kw)
    def msg(i, text, x, y, w=300):
        add(i, maxclass="message", text=text, numinlets=2, numoutlets=1, outlettype=[""], patching_rect=[x, y, w, 22])
    def wire(a, ao, b, bi):
        lines.append({"patchline": {"source": ["obj-%d" % a, ao], "destination": ["obj-%d" % b, bi]}})
    return add, obj, msg, wire

# ---------------------------------------------------------------- floating window subpatcher
sb, sl = [], []
add, obj, msg, wire = make(sb, sl)
add(1, maxclass="inlet", numinlets=0, numoutlets=1, outlettype=[""], patching_rect=[20, 420, 30, 30], comment="script / window messages")
obj(2, "thispatcher", 1, ["", ""], 20, 470, 70, save=["#N", "thispatcher", ";", "#Q", "end", ";"])
add(3, maxclass="outlet", numinlets=1, numoutlets=0, patching_rect=[140, 470, 30, 30], varname="fout", comment="messages from the page")
wire(1, 0, 2, 0)
sub = {
    "fileversion": 1, "appversion": {"major": 8, "minor": 5, "revision": 8, "architecture": "x64", "modernui": 1},
    "classnamespace": "box", "rect": [90.0, 110.0, float(FW), float(FH)],
    "bglocked": 0, "openinpresentation": 1, "toolbarvisible": 0, "statusbarvisible": 0,
    "enablehscroll": 0, "enablevscroll": 0, "title": "Hand Chords",
    "editing_bgcolor": rgb(BG), "locked_bgcolor": rgb(BG),
    "default_fontsize": 10.0, "default_fontface": 0, "default_fontname": "Arial",
    "gridonopen": 1, "gridsize": [8.0, 8.0], "boxes": sb, "lines": sl,
}

# ---------------------------------------------------------------- device
boxes, lines = [], []
add, obj, msg, wire = make(boxes, lines)
def btn(i, text, x, y, py):
    add(i, maxclass="textbutton", text=text, mode=0, numinlets=1, numoutlets=3, outlettype=["", "", "int"],
        parameter_enable=0, rounded=0.0, fontname="Menlo", fontsize=10.0,
        bgcolor=rgb(SURF), bgovercolor=rgb(LINE), textcolor=rgb(TEXT), textovercolor=rgb(TEXT), bordercolor=rgb(LINE),
        patching_rect=[x, y, 60, 22], presentation=1, presentation_rect=[4, py, BTN_W, 22])

add(30, maxclass="panel", numinlets=1, numoutlets=0, mode=0, rounded=0, background=1,
    bgcolor=rgb(BG), border=0, patching_rect=[620, 400, 100, 40], presentation=1, presentation_rect=[0, 0, WEB_X + WEB_W, H])

# MIDI thru
obj(1, "midiin", 1, ["int"], 30, 30, 50); obj(2, "midiout", 1, [], 30, 70, 55); wire(1, 0, 2, 0)

btn(3, "Start", 150, 30, 6); btn(23, "Float", 420, 30, 32); btn(4, "Stop", 700, 30, 58); btn(5, "Help", 940, 30, 141)

obj(13, "thispatcher", 1, ["", ""], 150, 300, 70, save=["#N", "thispatcher", ";", "#Q", "end", ";"])
obj(24, "pcontrol", 1, [""], 520, 300, 60)
add(25, maxclass="newobj", text="p floatview", numinlets=1, numoutlets=1, outlettype=[""], patching_rect=[420, 340, 70, 22],
    varname="fv", patcher=sub)

DEL_IN, DEL_FL = "script delete web", "script delete fweb"
HINT = "script sendbox hint presentation %d"

# Start: silence, drop any old view, create the view inside the device, then load the page
obj(6, "t b b", 1, ["bang", "bang"], 150, 70, 60)
obj(35, "delay 400", 2, ["bang"], 150, 100, 60)
msg(7, (HINT % 0) + ", script newdefault web 150 380 jweb, "
       "script sendbox web patching_rect 150 380 %d %d, script sendbox web presentation 1, "
       "script sendbox web presentation_rect %d 0 %d %d, script connect web 0 router 0" % (WEB_W, H, WEB_X, WEB_W, H),
    230, 110, 170)
msg(26, DEL_FL, 230, 140, 110); msg(27, "close", 350, 140, 40)

# Float: silence, drop any old view, create the view in the floating window, then load the page
obj(28, "t b b", 1, ["bang", "bang"], 420, 70, 60)
obj(36, "delay 400", 2, ["bang"], 420, 100, 60)
msg(29, (HINT % 1) + ", script send hint set Playing in the floating window. Press Start to bring it back here or Stop to end.", 420, 170, 200)
msg(31, "script newdefault fweb 0 0 jweb, script sendbox fweb patching_rect 0 0 %d %d, "
        "script sendbox fweb presentation 1, script sendbox fweb presentation_rect 0 0 %d %d, "
        "script connect fweb 0 fout 0, window flags float, window flags nogrow, window flags nozoom, "
        "window size 90 110 %d %d, window exec" % (FW, FH, FW, FH, 90 + FW, 110 + FH), 420, 200, 200)
msg(32, "open", 640, 200, 40)

# Page load (sent to both possible views; the one that does not exist ignores it)
obj(8, "delay 300", 2, ["bang"], 150, 200, 60)
msg(9, "script send web readfile handchords.html", 150, 240, 230)
msg(33, "script send fweb readfile handchords.html", 420, 240, 230)
# 2nd try, 2.5 s later if the page has not said "ready": ask Max for this device's folder and load by full path
obj(10, "delay 2500", 2, ["bang"], 700, 200, 65)
msg(40, "path", 700, 240, 34)
obj(41, "route path", 1, ["", ""], 760, 300, 70)
obj(42, "sprintf symout %s/handchords.html", 1, [""], 760, 330, 190)
obj(43, "prepend script send web readfile", 1, [""], 760, 360, 190)
obj(44, "prepend script send fweb readfile", 1, [""], 960, 360, 195)
# 3rd try (author's Mac only), 5 s after the 2nd
obj(45, "delay 5000", 2, ["bang"], 1000, 200, 65)
msg(11, "script send web url " + fallback, 1000, 240, 200)
msg(34, "script send fweb url " + fallback, 1000, 270, 200)
msg(12, "stop", 800, 170, 34)

# Stop: silence, cancel the fallback, delete both views (camera is released), close the window
obj(14, "t b b", 1, ["bang", "bang"], 700, 70, 40)
msg(15, DEL_IN + ", " + (HINT % 1) + ", script send hint set Press Start for the camera here or Float for a window on top.", 700, 110, 200)

# Messages coming out of the page
obj(16, "route note cc ready", 1, ["", "", "", ""], 150, 580, 120, varname="router")
obj(17, "flush", 2, ["int", "int"], 150, 620, 50)
obj(18, "noteout", 3, [], 150, 660, 55)
obj(19, "ctlout", 3, [], 240, 660, 50)

msg(20, ";\rmax launchbrowser " + HELP_URL, 940, 70, 260)

add(21, maxclass="comment", numinlets=1, numoutlets=0, linecount=2, textjustification=1, varname="hint",
    fontname="Menlo", fontsize=10.0, textcolor=rgb(DIM),
    text="Press Start for the camera here or Float for a window on top.",
    patching_rect=[620, 460, 300, 34], presentation=1, presentation_rect=[WEB_X + 60, 66, WEB_W - 120, 34])
add(22, maxclass="comment", numinlets=1, numoutlets=0, linecount=2, patching_rect=[300, 580, 460, 34],
    text="Page sends: note <pitch> <velocity>, cc <value> <controller>, ready. The jweb ('web' here, "
         "'fweb' inside p floatview) is scripted in on Start / Float and connected to this route.")

# Start: stop everything, wait, create the view in the device, load the page
wire(3, 0, 6, 0)
wire(6, 1, 14, 0)
wire(6, 0, 35, 0); wire(35, 0, 8, 0); wire(35, 0, 7, 0); wire(7, 0, 13, 0)
# Float: stop everything, wait, open the window, create the view there, load the page
wire(23, 0, 28, 0)
wire(28, 1, 14, 0)
wire(28, 0, 36, 0); wire(36, 0, 8, 0); wire(36, 0, 29, 0); wire(29, 0, 13, 0)
wire(36, 0, 32, 0); wire(32, 0, 24, 0); wire(36, 0, 31, 0); wire(31, 0, 25, 0)
wire(24, 0, 25, 0)
# load + fallback
wire(8, 0, 10, 0); wire(8, 0, 9, 0); wire(8, 0, 33, 0); wire(9, 0, 13, 0); wire(33, 0, 25, 0)
wire(10, 0, 45, 0); wire(10, 0, 40, 0); wire(40, 0, 13, 0)
wire(13, 0, 41, 0); wire(13, 1, 41, 0); wire(41, 0, 42, 0)
wire(42, 0, 43, 0); wire(43, 0, 13, 0); wire(42, 0, 44, 0); wire(44, 0, 25, 0)
wire(45, 0, 11, 0); wire(45, 0, 34, 0); wire(11, 0, 13, 0); wire(34, 0, 25, 0)
wire(16, 2, 12, 0); wire(12, 0, 10, 0); wire(12, 0, 8, 0); wire(12, 0, 45, 0)
obj(37, "t b", 1, ["bang"], 860, 110, 30); msg(38, "stop", 860, 140, 34); wire(37, 0, 38, 0); wire(38, 0, 35, 0); wire(38, 0, 36, 0)
# Stop
wire(4, 0, 14, 0)
wire(14, 1, 17, 0); wire(14, 1, 12, 0); wire(14, 1, 37, 0)
wire(14, 0, 15, 0); wire(15, 0, 13, 0); wire(14, 0, 26, 0); wire(14, 0, 27, 0)
wire(26, 0, 25, 0); wire(27, 0, 24, 0)
# page -> MIDI
wire(25, 0, 16, 0)
wire(16, 0, 17, 0); wire(17, 0, 18, 0); wire(17, 1, 18, 1)
wire(16, 1, 19, 0)
wire(5, 0, 20, 0)

W = WEB_X + WEB_W
patcher = {"patcher": {
    "fileversion": 1,
    "appversion": {"major": 8, "minor": 5, "revision": 8, "architecture": "x64", "modernui": 1},
    "classnamespace": "box",
    "rect": [80, 100, 1240, 760],
    "openrect": [0.0, 0.0, float(W), float(H)],
    "bglocked": 0, "openinpresentation": 1,
    "default_fontsize": 10.0, "default_fontface": 0, "default_fontname": "Arial Bold",
    "gridonopen": 1, "gridsize": [8.0, 8.0], "toolbarvisible": 1,
    "devicewidth": float(W),
    "description": "Hand Chords: play chords with your hands through the camera.",
    "boxes": boxes, "lines": lines,
}}
data = json.dumps(patcher, indent=1).encode("utf-8") + b"\n\x00"
hdr = b"ampf" + struct.pack("<I", 4) + b"mmmm" + b"meta" + struct.pack("<II", 4, 0) + b"ptch" + struct.pack("<I", len(data))
out = os.path.join(here, "Hand Chords.amxd")
open(out, "wb").write(hdr + data)
print("wrote", out, len(hdr) + len(data), "bytes")
