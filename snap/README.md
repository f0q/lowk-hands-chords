# Hand Chords for Snapchat

A Snapchat Lens version of the browser instrument: the left hand picks the chord, the right hand plays it, and the lens makes the sound itself. No MIDI (a Lens cannot send it).

State: the script is written and its logic is tested (`node snap/test.js`). It has not run inside Lens Studio or Snapchat yet. The steps below build the Lens project around it.

## Files

- `HandChords.js`: the whole lens: chord maths and gesture rules (same as `device/handchords.html`), a small synth, and the Lens Studio wiring.
- `test.js`: checks the chords and finger patterns against the page's own code, the hold and dropout timing, and the synth output.

## Build the Lens (Lens Studio 5)

1. Install Lens Studio from https://ar.snap.com/lens-studio and sign in with a Snapchat account.
2. New project. In the Scene Hierarchy: **+ > Tracking > Hand Tracking 3D**. This adds "3D Hand Tracking Left" and "3D Hand Tracking Right", each with its own hand tracking asset (one for each hand; Lens Studio 5.26 has no "Two hands" option). On both Object Tracking 3D components set **Tracking Mode** to **Attachment** (the script also sets it), otherwise every joint sits at the centre of the hand and no fingers are seen.
3. Asset Browser: **+ > Audio Output**. Add an **Audio** component to any scene object, set its Audio Track to the Audio Output asset, and turn on **Autoplay Loop** and **Mix to Snap** (so recorded Snaps have the sound).
4. Add **Screen Text** objects (LOWK look: IBM Plex Mono, lime/pink on navy): chord name, chord detail, sound name, hint, start guide, a KEY button, a `?` help button, a HIDE button, a help panel, and seven small ones for the degree strip I to VII. For the drawn hands, add a Box mesh asset and two Unlit materials (lime `#b4f23d` for the left hand, pink `#ff4fb8` for the right).
5. Import `HandChords.js` into the Asset Browser, add it as a Script component on a scene object, and set its inputs:
   - Hand tracking (first) / (second): the two Object Tracking 3D components from step 2
   - Camera: the main camera
   - Audio Output asset: the asset from step 3
   - Chord name / detail / sound / hint / guide texts, Key button / Help button / Help panel / Hide button texts, and the Degree strip (seven texts, I to VII in order): from step 4
   - Hand mesh, Left / Right hand material: from step 4 (turn off Draw hands to skip them)
   - Key, Scale, Octave, Sound: as you like
6. Preview with the front camera on a phone (Send to Snapchat). Tap changes the sound.

## If a hand does nothing

Turn on **Print joint check** on the script and look at the Logger. It prints any joint name that is not tracking. The names are in the `JOINTS` table at the top of `HandChords.js`; the wrist name (`wrist`) is the one not confirmed from the docs. Copy the right name from the Attachment Points list of the Object Tracking 3D component.

## Differences from the browser version

- Five sounds (Pad, Keys, Strings, Organ, Harp) with filter envelope, vibrato and a small room reverb, instead of the page's twelve; the octave is set in Lens Studio; key and major/minor can also be changed on screen.
- Finger detection uses Snapchat's 3D hand joints instead of MediaPipe, so the thresholds (1.2 and 1.25 in `analyse`) may need a small adjustment after trying it on a phone.
- The hands are drawn as square joints and lines (lime = left, pink = right). The lens shows a chord card, a I-VII strip (lime = picked, pink = sounding), the sound name and a start guide that fades once both hands are up. `?` opens the gesture list (a tap anywhere closes it); HIDE leaves only the chord name, SHOW brings the rest back. KEY steps through the twelve keys and tapping the chord name swaps major and minor (the inspector's key and scale are only the starting point).

## Karaoke lens (a second Lens): NOT CONTINUED

**Stopped on 2026-12-31 by the owner's decision. Never published. Files are kept for reference: do not delete them, and do not continue the work unless the owner asks.** They are kept on the owner's disk and left out of git (`.gitignore`).

`snap/lens/HandChordsKaraoke/` is a separate Lens Studio project: a song menu, a 3-2-1 countdown, hand shapes at the left and right and the words in the middle. It has no tempo: every chord waits until the player plays it, then its words stay lit until the next one. The screen shows every word from the chord that sounds to the next chord to play (up to six lines; the test checks that nothing is hidden). The same chord twice in a row needs the right hand to close in between. The right hand works as in the instrument: one finger is the plain chord, more fingers change its voicing. `- KEY C +` moves the song up or down in semitones (six each way, remembered per song); the home chord sounds at the start and after each change, to find the first note. Nothing has a background, so the player stays visible; texts and hands have a dark outline instead (set in `karaoke.js`). A new project identity (`documentId`) keeps it apart from the first Lens.

```
python3 snap/karaoke/build.py      # writes Assets/Karaoke.js and the hand cards (Chrome and Pillow; --no-cards skips them)
node snap/karaoke/test.js          # player, rows of words; -v prints the rows; add node --jitless for phone-like synth timing
```

- `Assets/Karaoke.js` is generated: edit `snap/karaoke/karaoke.js` (player and screen), `snap/HandChords.js` (chords, gestures, synth, hand tracking) or the songs in `docs/make_docs.py`, then build. The markers `CORE-BEGIN`/`CORE-END`, `hand tracking:` and `on-screen parts` in `HandChords.js` are where the build cuts; keep them.
- Songs come from the website's karaoke list. `PICK` in `build.py` says which ones and in what order (eight fit the menu). A new song needs a new build and a Lens update.
- Only songs with words, and the words must be in the public domain.
- The script makes every part of the screen from two hidden objects in the scene: `Text Template` and `Image Template`. Positions and sizes are in `karaoke.js`.
- Not checked yet on a phone: hand tracking, sound, and by ear the chords of House of the Rising Sun.
