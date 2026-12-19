# MAQAM Stream Sound Lab (experimental)

A browser-based MIDI/SoundFont audition page for the `maqam-stream-ai` project.

## What works in this first slice
- Load a MIDI file from your computer.
- Load a local SF2, SF3, or DLS sound bank.
- Play/pause/stop and seek through the MIDI.
- Change the General MIDI program on channel 1 for quick audition.
- Play notes directly from the on-screen keyboard.
- The MIDI and SoundFont files are processed in the browser; the page does not upload them.

## Run locally (Windows / macOS / Linux)
Install Node.js 20 or newer, then from this directory:

```bash
npm install
npm run dev
```

Open the local URL printed by Vite (normally http://localhost:4173). Select a SoundFont file, then select a MIDI file. Browser audio starts after pressing a playback or keyboard control.

For a production build:

```bash
npm run build
npm run preview
```

## Important limitations
- This is a first playable audition tool, not yet a complete DAW or multitrack mixer.
- Program changes are a quick audition override; MIDI tracks may send their own program changes.
- Arabic quarter-tone playback depends on the MIDI's pitch-bend/MPE data, the selected synth, and the SoundFont. It must be checked by ear; not every bank responds identically.
- SoundFont code and sound-bank content have separate licenses. This page does not redistribute a bank. Check the bank's own license before sharing it.
- The synthesizer dependency is SpessaSynth (`spessasynth_lib`, Apache-2.0). Its AudioWorklet processor is copied into the built site from the pinned npm dependency.

## Engine references
- https://github.com/spessasus/spessasynth_lib
- https://spessasus.github.io/spessasynth_lib/
- https://github.com/Meowchestra/SoundFonts
- https://musescore.org/en/handbook/3/soundfonts-and-sfz-files
