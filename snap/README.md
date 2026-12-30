# Hand Chords for Snapchat

A Snapchat Lens version of the browser instrument: the left hand picks the chord, the right hand plays it, and the lens makes the sound itself. No MIDI (a Lens cannot send it).

State: the script is written and its logic is tested (`node snap/test.js`). It has not run inside Lens Studio or Snapchat yet. The steps below build the Lens project around it.

## Files

- `HandChords.js`: the whole lens: chord maths and gesture rules (same as `device/handchords.html`), a small synth, and the Lens Studio wiring.
- `test.js`: checks the chords and finger patterns against the page's own code, the hold and dropout timing, and the synth output.

## Build the Lens (Lens Studio 5)

1. Install Lens Studio from https://ar.snap.com/lens-studio and sign in with a Snapchat account.
2. New project. In the Scene Hierarchy: **+ > Tracking > Hand Tracking 3D**. This adds "3D Hand Tracking Left" and "3D Hand Tracking Right", each with its own hand tracking asset. On one of the assets turn on **Two hands**.
3. Asset Browser: **+ > Audio Output**. Add an **Audio** component to any scene object, set its Audio Track to the Audio Output asset, and turn on **Autoplay Loop** and **Mix to Snap** (so recorded Snaps have the sound).
4. Add two **Screen Text** objects: a large one for the chord name, a small one for the hint.
5. Import `HandChords.js` into the Asset Browser, add it as a Script component on a scene object, and set its inputs:
   - Hand tracking (first) / (second): the two Object Tracking 3D components from step 2
   - Camera: the main camera
   - Audio Output asset: the asset from step 3
   - Chord text / Hint text: the two texts from step 4
   - Key, Scale, Octave, Sound: as you like
6. Preview with the front camera on a phone (Send to Snapchat). Tap changes the sound.

## If a hand does nothing

Turn on **Print joint check** on the script and look at the Logger. It prints any joint name that is not tracking. The names are in the `JOINTS` table at the top of `HandChords.js`; the wrist name (`wrist`) is the one not confirmed from the docs. Copy the right name from the Attachment Points list of the Object Tracking 3D component.

## Differences from the browser version

- Four sounds instead of twelve; key, scale and octave are set in Lens Studio, not by the person using the lens.
- Finger detection uses Snapchat's 3D hand joints instead of MediaPipe, so the thresholds (1.2 and 1.25 in `analyse`) may need a small adjustment after trying it on a phone.
- The hands are not outlined; the lens shows the chord name and a hint.
