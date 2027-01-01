# Handover: build the Hand Chords Lens in Lens Studio

For the agent (or person) who assembles the Lens. Read `snap/README.md` first; it has the six build steps.

## Where things stand

- Repo: `/Users/jams/myprojects/Handchords`, branch `snap-lens` (local only, not pushed; `main` and the live site are untouched). Everything for the lens is in `snap/`.
- `snap/HandChords.js` is complete as a script. `node snap/test.js` passes: chords and finger patterns match `device/handchords.html`, timing and synth are checked.
- The Lens project is `snap/lens/HandChords/HandChords.esproj` (Lens Studio 5.26). It runs in the Lens Studio preview: the joint check passes and the joint names match `JOINTS`. It has not run on a phone or in Snapchat yet.

## What to do

1. Install Lens Studio (https://ar.snap.com/lens-studio). The owner signs in with their own Snapchat account; do not enter credentials for them.
2. Create a new project and save it in `snap/lens/` so it lives with the script.
3. Follow steps 2 to 5 of `snap/README.md` (Hand Tracking 3D with Two hands on, Audio Output asset + Audio component, two Screen Texts, the script and its inputs).
4. Turn on **Print joint check** on the script, show both hands in the preview and read the Logger.
5. Test on a phone with the front camera (Send to Snapchat), with the owner's hands.

## Known unknowns (check these first)

- **Wrist joint name.** `JOINTS.wrist = 'wrist'` is a guess; Snap's docs only show the names in a screenshot. Finger names follow `thumb-0..3`, `index-0..3`, `mid-0..3`, `ring-0..3`, `pinky-0..3` (3 = tip). The real names are in the Attachment Points list of the Object Tracking 3D component. Fix the `JOINTS` table if the joint check complains.
- **`createAttachmentPoint` with a wrong name.** Behaviour is undocumented; the script wraps it in try/catch and prints the name.
- **Finger thresholds.** `analyse()` uses 1.2 (fingers) and 1.25 (thumb) on 3D distances; the page uses the same numbers on 2D MediaPipe points. Tune on a real hand.
- **Mirroring.** Left/right is decided by screen position (`sx < 0.5` is the left hand), assuming the front camera shows a mirror image. If the hands are swapped on the phone, use `1 - sx` in `analyse()`.
- **Audio.** The script writes mono 44.1 kHz frames with `enqueueAudioFrame` every update, sized by `getPreferredFrameSize()`. If the sound crackles, try 32000 for `SR` in `startLens()`. Check that a recorded Snap has the sound (Mix to Snap).
- **`camera.aspect`.** Used for the tilt angle, with 9:16 as fallback.

## Rules from the owner

- Keep the LOWK look (navy `#070b2e`, pink `#ff4fb8`, lime `#b4f23d`, monospace, square corners) for the on-screen text.
- No credentials in any file or chat. Do not push or publish the Lens without asking.
- After any change to the chord or gesture rules, run `node snap/test.js`; the rules must stay identical to `device/handchords.html`.
- Publishing a Lens to Snapchat is public: ask the owner before submitting.

## Not done, by choice

Hand outlines on screen, the other eight sounds, and in-lens key/scale choice. Add them only if the owner asks.
