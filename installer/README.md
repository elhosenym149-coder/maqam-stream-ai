# MAQAM Stream Sound Lab — Windows Setup

## Installer experience
A branded Windows x64 setup wizard with Arabic and English UI, MAQAM purple/graphite visual identity, license notices, install location selection, optional desktop shortcut, and optional local AI environment setup.

## What it installs
- Local LiveSynth bridge API, bound only to 127.0.0.1.
- Start/stop shortcuts for the local AI bridge.
- Link to the hosted Sound Lab web interface.
- Optional isolated Python environment with LiveSynth, PyTorch, FastAPI, and audio dependencies.

## Requirements
- 64-bit Windows 10/11.
- Internet access for Python/package downloads and first model download.
- NVIDIA GPU recommended for practical acceleration. LiveSynth can select CPU if CUDA is unavailable, but rendering can be slow.
- The model weights (~439 MB) and CLAP encoder are downloaded when the model is first loaded, not embedded in the installer.

## Build
The GitHub Actions workflow compiles the Inno Setup script on Windows and publishes the installer as a prerelease asset. The setup binary is unsigned; Windows SmartScreen may show an unknown-publisher notice.

## Privacy
The bridge listens only on 127.0.0.1. MIDI and reference recordings are sent from the browser to the local computer bridge, not to a hosted inference server.

## Uninstall
Use Windows Settings > Apps > Installed apps > MAQAM Stream Sound Lab. The uninstaller stops the local bridge and removes installed program files. The isolated Python environment is inside the install directory and is removed with it. Downloaded model caches may remain under the user's Hugging Face cache.
