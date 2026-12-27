# LOWK Hand Chords

A Max for Live MIDI device that turns hand gestures in front of your camera into MIDI chords for any instrument in Ableton Live. You see yourself in the device, your left hand picks the chord, and your right hand plays it.

Website: https://hchords.lowk.cc · Tutorial: [online](https://hchords.lowk.cc/tutorial.html) or [docs/tutorial.pdf](docs/tutorial.pdf) · Live demo on the website

**Status: early preview (v0.3).** Runs in Live 11.3.43 on macOS (camera, tracking and chords confirmed). The floating window and Windows are not yet confirmed.

## Requirements

- Ableton Live with Max for Live (Suite, or Standard with the Max for Live add-on)
- A webcam
- An internet connection when you press Start, until the tracking model is bundled (the library already is; see Known issues)
- One device file for both macOS and Windows

## Install

1. Copy `device/Hand Chords.amxd` and `device/handchords.html` into one folder inside your Ableton User Library, for example `User Library/HandChords/`.
2. Drag **Hand Chords** onto a MIDI track and put any instrument after it.
3. Press **Start** (camera inside the device) or **Float** (a larger window that stays on top), and allow the camera.

## Gestures

| Hand | Gesture | Result |
|---|---|---|
| Left (left half of the picture) | 1 to 5 fingers | Chords I to V of the chosen key |
| Left | Thumb + pinky / index + pinky | VI / VII |
| Left | Tilt more than about 30° | Swap major and minor |
| Left | Fist, or hand away | Keeps the last chord |
| Right (right half) | 1 / 2 / 3 / 4 fingers | Triad / 1st inversion / 7th / 9th |
| Right | Thumb out | Adds a bass note one octave down |
| Right | Fist, or hand away | Silence |
| Right, left or off (the **Loud** setting) | Height | Velocity, and CC 11 if **CC** is ticked |
| Right | Tilt | CC 74 if **CC** is ticked |

## How it works

```
camera -> jweb page (MediaPipe Hand Landmarker, in-browser) -> gesture logic -> window.max.outlet
       -> Max: route note / cc -> flush -> noteout / ctlout -> next device on the track
```

- `device/handchords.html` holds everything: camera, tracking, gesture classification, chord building, the picture and the controls. Opened in a normal browser it sends to the first Web MIDI output instead, which is handy for testing without Live.
- `device/Hand Chords.amxd` is a small Max patch with Start, Float, Stop and Help buttons. The browser view (`jweb`) is not saved in the patch. It is scripted in when you press Start (inside the device) or Float (inside a floating subpatcher window) and deleted on Stop, so loading the device or a Live set never starts the embedded browser or the camera.
- The camera choice and settings are kept in the page's local storage. Without a saved choice, phone cameras (Continuity Camera) are skipped.
- Opened in a normal browser, the same page plays a small built-in synth, so it can be tried without Live. With `?demo` it runs two drawn hands and no camera until you press Use my camera. The website's opening is this page.
- `device/build_amxd.py` generates the `.amxd` from Python, so the patch is reviewable as text.
- A gesture must be stable for 80 ms before it plays. The right hand may drop out for 250 ms before notes stop.

## Build

```
python3 device/build_amxd.py          # writes device/Hand Chords.amxd
python3 docs/make_docs.py             # writes site/index.html, site/tutorial.html, site/demo.html, docs/tutorial.print.html
```

The tutorial PDF is printed from `docs/tutorial.print.html` with headless Chrome. `site/demo.html` is a copy of the device page; with `?demo` it plays drawn hands.

## Known issues

- **One crash on Live 11.3.43 under Rosetta on Apple silicon (bundled Max 8.5.8, CEF 96)** with the first build, which created the browser view while the device loaded. The crash report shows a trap inside `cef_initialize`, called from `jweb` creation. It has not recurred since the view is created on Start, but the cause is not pinned down.
- Loading the page depends on Max finding `handchords.html` next to the device: first by search path, then by asking Max for the device's folder. Windows is untested: `test/HandChords-Windows-test.zip` is a test kit with a one-page checklist.
- Offline use is half done: the MediaPipe library ships in `device/vendor/`, and the page tries those files before the internet. The model file (`vendor/hand_landmarker.task`) is not in the repo yet, and whether Max's built-in browser may read local files this way is not confirmed. The fps line says `offline` when everything came from disk.
- Finger detection thresholds, especially the thumb, are first guesses and need tuning on real hands.
- CC 11 and CC 74 are not understood by every instrument.

## Roadmap

- Confirm the floating window on macOS, then the whole device on Windows
- Frozen single-file release, offline tracking files
- Resizable floating window
- Chord changes quantised to the beat
- Map hand height and tilt to any Live parameter

## References and credits

- [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) (Google, Apache 2.0): the hand tracking model and runtime, loaded from `@mediapipe/tasks-vision`.
- [jweb-hands-landmarker](https://github.com/lysdexic-audio/jweb-hands-landmarker) by lysdexic-audio: showed that MediaPipe hand tracking runs inside Max's `jweb`.
- [gesture-synth](https://github.com/ericwei97-cloud/gesture-synth) by ericwei97-cloud and [dj-hands](https://github.com/yusif-projects/dj-hands) by yusif-projects: the projects that prompted the idea. No code from either is used here.
- [Max for Live](https://docs.cycling74.com/userguide/m4l/_m4l_overview/) documentation by Cycling '74.

## License

[PolyForm Noncommercial 1.0.0](LICENSE.md): free to use, change and share for non-commercial purposes. MediaPipe is loaded at run time under its own Apache 2.0 license.
