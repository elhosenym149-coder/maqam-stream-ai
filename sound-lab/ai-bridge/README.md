# LiveSynth local AI bridge

This is the first real neural-instrument integration for Sound Lab. It runs the
open LiveSynth model on the user's own computer and returns rendered WAV audio
for the MIDI uploaded from the browser.

## What the integration does

- MIDI + text prompt -> AI instrument audio.
- MIDI + a short reference recording -> cloned timbre audio.
- MIDI + one of the model's 53 built-in NSynth timbre presets -> audio.
- Exports a 48 kHz WAV that can be auditioned and downloaded in Sound Lab.

The browser calls `http://127.0.0.1:8765`. MIDI and reference audio are sent
only to the local bridge, not to a hosted inference service.

## Windows setup

**Hardware note:** On Windows, LiveSynth uses PyTorch and can fall back to CPU; an NVIDIA CUDA GPU is recommended for practical speed. Use Python 3.10, 3.11, or 3.12. The professional Windows installer provisions Python 3.12 if needed.

1. Run the MAQAM Stream Sound Lab setup program.
2. Leave the local AI engine option selected if you want neural instrument generation.
3. After setup, use the Start Menu shortcut to launch the local bridge and open Sound Lab.
4. Keep the console open. On first use, LiveSynth downloads about 400 MB of
   model weights and its CLAP timbre encoder from Hugging Face.
5. Open the Sound Lab page on the same computer, click **فحص الاتصال**, and
   wait for the preset list to load. This first connection loads the model.
6. Load a MIDI file in the Sound Lab. Enter an English timbre description,
   select a preset, or upload a short reference recording, then click
   **ولّد صوت AI**.

The model can take time to initialize and render. The first generation is not
instantaneous.

## Run manually

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn server:app --host 127.0.0.1 --port 8765
```

## API

- `GET /api/health`: service status (does not load the model).
- `GET /api/presets`: loads LiveSynth if necessary and returns preset names.
- `POST /api/render`: multipart fields `midi` plus one of `prompt`,
  `preset`, or `reference`; returns PCM WAV.

## Model, code, and licensing

- LiveSynth code and weights: MIT.
- Upstream: https://github.com/KyungsuKim42/livesynth
- Model weights: https://huggingface.co/KyungsuKim/LiveSynth
- Reference recordings/presets are based on NSynth (CC BY 4.0).
- LiveSynth uses LAION-CLAP for audio/text timbre embeddings. Review the
  upstream dependency and model terms before redistribution.

## Important limits

- This is a local inference bridge, not a hosted GPU service. A GitHub Pages
  website cannot run the neural weights itself.
- The bridge is bound to loopback (127.0.0.1), not exposed to the public
  internet. Open the Sound Lab in a browser on the same computer.
- Current LiveSynth API renders MIDI into a single generated timbre. It does
  not yet preserve a separate sound choice for every MIDI track/instrument.
- Validate microtonal pitch bends and MPE behavior by listening; this first
  neural adapter does not claim exact quarter-tone support.
- Magenta RealTime 2 is listed in the UI as a future adapter, but its current
  ready-made local apps target Apple Silicon and it is not connected to this
  Windows bridge.
