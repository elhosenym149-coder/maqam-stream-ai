# MAQAM Stream Sound Lab (experimental)

A browser-based MIDI/SoundFont audition page for the `maqam-stream-ai` project.

## What works in this first slice
- Load a MIDI file from your computer.
- Load the GeneralUser GS SF3 bank from the Sound Lab with one click (downloaded directly into the browser; no manual file handling).
- Optionally load a local SF2, SF3, or DLS sound bank.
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

Open the local URL printed by Vite (normally http://localhost:4173). Click **Load GeneralUser GS**, wait for the bank to load, then select a MIDI file. You can also choose another local SoundFont. Browser audio starts after pressing a playback or keyboard control.

For a production build:

```bash
npm run build
npm run preview
```

## Important limitations
- This is a first playable audition tool, not yet a complete DAW or multitrack mixer.
- Program changes are a quick audition override; MIDI tracks may send their own program changes.
- Arabic quarter-tone playback depends on the MIDI's pitch-bend/MPE data, the selected synth, and the SoundFont. It must be checked by ear; not every bank responds identically.
- The default GeneralUser GS bank is fetched at runtime from the SpessaSynth project's bundled SF3 copy. SoundFont author: S. Christian Collins; see https://www.schristiancollins.com/generaluser for the bank's license and current version. The app does not bundle the bank in this repository.
- The synthesizer dependency is SpessaSynth (`spessasynth_lib`, Apache-2.0). Its AudioWorklet processor is copied into the built site from the pinned npm dependency.

## Engine and sound-bank references
- https://www.schristiancollins.com/generaluser
- https://github.com/spessasus/SpessaSynth/blob/master/soundfonts/GeneralUserGS.sf3


- https://github.com/spessasus/spessasynth_lib
- https://spessasus.github.io/spessasynth_lib/
- https://github.com/Meowchestra/SoundFonts
- https://musescore.org/en/handbook/3/soundfonts-and-sfz-files
