# LOWK Hand Chords

[![Hand Chords: play chords in Ableton Live with your hands](docs/img/social.png)](https://hchords.lowk.cc)

A Max for Live MIDI device that turns hand gestures in front of your camera into MIDI chords for any instrument in Ableton Live. You see yourself in the device, your left hand picks the chord, and your right hand plays it.

Website with a playable demo: https://hchords.lowk.cc · [Karaoke](https://hchords.lowk.cc/play.html) · [Tutorial](https://hchords.lowk.cc/tutorial.html) · [Songbook](https://hchords.lowk.cc/songs.html) ([PDF](docs/songbook.pdf))

**Status: early preview (v0.5).** For macOS and Windows.

| In the device (**Start**) | In a window on top of Live (**Float**) |
|---|---|
| ![The device view: the picture with both hands outlined, the chord name and the settings](docs/img/device.png) | ![The floating window: a larger picture with the chord written on it](docs/img/float.png) |

The pictures use drawn hands. In Live you see your camera, mirrored.

## Karaoke

[![The karaoke page: the words and chords of Greensleeves and the hand shapes laid over the picture](docs/img/play.png)](https://hchords.lowk.cc/play.html)

[Karaoke](https://hchords.lowk.cc/play.html) runs the instrument in the browser and lays the words, the chords and the hand shapes of ten public-domain songs over the picture. It has a song library with a link for each song (`play.html?song=<slug>`). The ten songs of the songbook are there too, as chords-only loops, plus one that is not in the songbook. Drawn hands can play the song for you, or you turn on your camera (and off again) and the words move on when your hands play the right chord. It runs full screen too.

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
| Right, left or fixed (the **Loud** setting) | Height | Velocity, and CC 11 if **CC** is ticked |
| Right | Tilt | CC 74 if **CC** is ticked |
| Right | Height or tilt | Moves a knob picked with **Map height** / **Map tilt** (see below) |

## Map tilt and Map height

Under Start, Float, Stop and Help there are two more buttons, **Map tilt** and **Map height**. Each has a small number box beside it: the depth, 0 to 100.

1. Start the camera (**Start** or **Float**). The hand moves nothing without it. It works whether or not **CC** is ticked.
2. Press **Map tilt** or **Map height**. The button turns pink and reads **Pick knob**.
3. Click any knob or slider in Live: a device parameter, a mixer control, a rack macro or a configured plugin parameter. The control that was already selected when you pressed the button is skipped, so click another control first, then the one you want.
4. The button reads **Tilt: on** or **Height: on**, and the right hand moves that control. Press the button again to let go.

The control's position when you pick it is the reference. Tilt: an upright hand leaves it there, and leaning left or right moves it down or up, by up to half the control's range either way at depth 100. Height: a raised hand leaves it there, and lowering the hand takes it down, all the way to its lowest at depth 100. Depth starts at 100 for tilt and 40 for height (gentle, because its usual target is loudness).

Velocity is fixed when a chord starts, so on an instrument that ignores CC 11, hand height only changes the next chord. To swell a held chord on any instrument, map height to a volume (the instrument's, or the gain of a Utility after it): set the volume where the loudest point should be, then map. Tilt mapped to a filter cutoff gives the brightness sweep on instruments that ignore CC 74.

The depth values are saved with the Live set. The mapping is not: after reopening a set, press the button and pick the control again.

## How it works

```
camera -> jweb page (MediaPipe Hand Landmarker, in-browser) -> gesture logic -> window.max.outlet
       -> Max: route note / cc / ready / tilt / height
            note, cc      -> flush -> noteout / ctlout -> next device on the track
            tilt, height  -> Map buttons -> live.remote~ -> the knob picked in Live
```

- `device/handchords.html` holds everything: camera, tracking, gesture classification, chord building, the picture and the controls. Opened in a normal browser it sends to the first Web MIDI output instead, which is handy for testing without Live.
- `device/Hand Chords.amxd` is a small Max patch with Start, Float, Stop, Help, Map tilt and Map height buttons. Inside Max the page also sends `tilt` and `height` (0 to 1, right hand). A Map button follows Live's selected parameter (`live.path`), reads its range and value (`live.object`) and moves it with `live.remote~`. Nothing in the Live API runs until a Map button is pressed. The browser view (`jweb`) is not saved in the patch. It is scripted in when you press Start (inside the device) or Float (inside a floating subpatcher window) and deleted on Stop, so loading the device or a Live set never starts the embedded browser or the camera.
- The camera choice and settings are kept in the page's local storage. Without a saved choice, phone cameras (Continuity Camera) are skipped.
- Opened in a normal browser, the same page plays a built-in synth with twelve sounds, so it can be tried without Live. The camera picture is cropped to fill the view, and the camera can be turned off and on again. With `?demo` it runs two drawn hands and no camera until you press Use my camera. The website's opening is this page.
- Framed inside another page of the same site, the page reports each chord it plays with `postMessage` and takes the key (and, with `?demo&ext`, the shapes of the drawn hands) from that page. With `?bare` the page shows only the picture and the parent page drives it. The karaoke page is built on this. None of it runs inside Max.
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

- **Live can crash on Start or Float if a plugin with a WebKit window was opened first** (seen twice on Live 11.3.43 with its bundled Max 8.5.8 and CEF 96, both times with the Lowk synth plugin). WebKit registers a memory zone, "WebKit Malloc", that has no `malloc` function. When Max's browser starts for the first time (`cef_initialize`, called from `jweb` creation), it checks every memory zone in Live and aborts on that one. This comes from the crash reports and the browser's code; it has not been reproduced on purpose in Live.
  - **Workaround:** after opening Live, press Start or Float in Hand Chords first, then open the plugin's window. If the plugin's window has already been open, even if it is closed now, save and restart Live before pressing Start.
  - The patch cannot prevent this, because it cannot change Live's memory zones.
- Loading the page depends on Max finding `handchords.html` next to the device: first by search path, then by asking Max for the device's folder. `test/HandChords-Windows-test.zip` is a Windows test kit with a one-page checklist.
- Offline use: the MediaPipe library and model ship in `device/vendor/`, and the page tries them before the internet. Whether Max's built-in browser may read them from disk is not confirmed. The fps line says `offline` when everything came from disk.
- Finger detection thresholds, especially the thumb, are first guesses and need tuning on real hands.
- CC 11 and CC 74 are not understood by every instrument.
- **Map tilt** and **Map height** work on macOS in Live 11.3.43. They have not been run on Windows. The mapping is not saved with the Live set (the depth is): press the button and pick the control again after reloading.

## Roadmap

- Frozen single-file release, offline tracking files
- Resizable floating window
- Chord changes quantised to the beat
- Save the mapping with the Live set

## References and credits

- [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) (Google, Apache 2.0): the hand tracking model and runtime, loaded from `@mediapipe/tasks-vision`.
- [jweb-hands-landmarker](https://github.com/lysdexic-audio/jweb-hands-landmarker) by lysdexic-audio: showed that MediaPipe hand tracking runs inside Max's `jweb`.
- [gesture-synth](https://github.com/ericwei97-cloud/gesture-synth) by ericwei97-cloud and [dj-hands](https://github.com/yusif-projects/dj-hands) by yusif-projects: the projects that prompted the idea. No code from either is used here.
- [Max for Live](https://docs.cycling74.com/userguide/m4l/_m4l_overview/) documentation by Cycling '74.

## License

[PolyForm Noncommercial 1.0.0](LICENSE.md): free to use, change and share for non-commercial purposes. MediaPipe is loaded at run time under its own Apache 2.0 license.
