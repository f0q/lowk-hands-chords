# LOWK Hand Chords

[![Hand Chords: play chords in Ableton Live with your hands](docs/img/social.png)](https://hchords.lowk.cc)

A Max for Live MIDI device that turns hand gestures in front of your camera into MIDI chords for any instrument in Ableton Live. You see yourself in the device, your left hand picks the chord, and your right hand plays it.

Website with a playable demo: https://hchords.lowk.cc · [Karaoke](https://hchords.lowk.cc/play.html) · [Tutorial](https://hchords.lowk.cc/tutorial.html) ([PDF](docs/tutorial.pdf)) · [Songbook](https://hchords.lowk.cc/songs.html) ([PDF](docs/songbook.pdf))

**Status: early preview (v0.4).** For macOS and Windows.

| In the device (**Start**) | In a window on top of Live (**Float**) |
|---|---|
| ![The device view: the picture with both hands outlined, the chord name and the settings](docs/img/device.png) | ![The floating window: a larger picture with the chord written on it](docs/img/float.png) |

The pictures use drawn hands. In Live you see your camera, mirrored.

## Karaoke

[![The karaoke page: the words and chords of Greensleeves and the hand shapes laid over the picture](docs/img/play.png)](https://hchords.lowk.cc/play.html)

[Karaoke](https://hchords.lowk.cc/play.html) runs the instrument in the browser and lays the words, the chords and the hand shapes of six public-domain songs over the picture. Drawn hands can play the song for you, or you turn on your camera and the words move on when your hands play the right chord.

## Requirements

- Ableton Live with Max for Live (Suite, or Standard with the Max for Live add-on)
- A webcam
- No internet needed if the bundled tracking files load; otherwise they are fetched online
- One device file for both macOS and Windows

## Install

1. Copy `device/Hand Chords.amxd`, `device/handchords.html` and the `device/vendor` folder into one folder inside your Ableton User Library, for example `User Library/HandChords/`. Or unzip `site/HandChords.zip` there.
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
- Framed inside another page of the same site, the page reports each chord it plays with `postMessage` and takes the key (and, with `?demo&ext`, the shapes of the drawn hands) from that page. The karaoke page is built on this. None of it runs inside Max.
- `device/build_amxd.py` generates the `.amxd` from Python, so the patch is reviewable as text.
- A gesture must be stable for 80 ms before it plays. The right hand may drop out for 250 ms before notes stop.

## Build

```
python3 device/build_amxd.py          # writes device/Hand Chords.amxd
python3 docs/make_docs.py             # writes the site pages (index, play, tutorial, songs, demo, favicon) and docs/*.print.html
python3 docs/make_images.py           # retakes the pictures in docs/img (needs Google Chrome and Pillow)
python3 docs/make_release.py          # prints the PDFs with headless Chrome and builds site/HandChords.zip and the test kit
```

`site/demo.html` is a copy of the device page; with `?demo` it plays drawn hands.

## Known issues

- **One crash on Live 11.3.43 under Rosetta on Apple silicon (bundled Max 8.5.8, CEF 96)** with the first build, which created the browser view while the device loaded. The crash report shows a trap inside `cef_initialize`, called from `jweb` creation. It has not recurred since the view is created on Start, but the cause is not pinned down.
- Loading the page depends on Max finding `handchords.html` next to the device: first by search path, then by asking Max for the device's folder. `test/HandChords-Windows-test.zip` is a Windows test kit with a one-page checklist.
- Offline use: the MediaPipe library and model ship in `device/vendor/`, and the page tries them before the internet. Whether Max's built-in browser may read them from disk is not confirmed. The fps line says `offline` when everything came from disk.
- Finger detection thresholds, especially the thumb, are first guesses and need tuning on real hands.
- CC 11 and CC 74 are not understood by every instrument.

## Roadmap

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
