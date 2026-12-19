# MAQAM Stream Sound Lab — Windows Setup

## Installer experience
A branded Windows x64 setup wizard with Arabic and English UI, MAQAM purple/graphite visual identity, license notices, install location selection, optional desktop shortcut, and optional local AI environment setup.

## What it installs
- The complete built Sound Lab web interface inside the installation folder.
- A localhost-only static web server at 127.0.0.1:4173.
- The local LiveSynth bridge API at 127.0.0.1:8765 when the optional AI dependencies are installed.
- Start/stop shortcuts and a MAQAM-branded application icon.
- An isolated Python runtime. If a compatible Python 3.10–3.12 runtime is not found, setup downloads Python 3.12.10 from python.org.

## Requirements
- 64-bit Windows 10/11.
- Internet access during setup for Python and optional AI packages, and during first AI model load.
- NVIDIA GPU recommended for practical acceleration. LiveSynth can select CPU if CUDA is unavailable, but rendering can be slow.
- Model weights (~439 MB) and the CLAP encoder download on first AI model load; they are not embedded in the installer.

## Build
GitHub Actions builds the local Sound Lab bundle, generates the installer artwork, compiles the Inno Setup wizard on Windows, and publishes the setup EXE as a prerelease asset. The setup binary is unsigned; Windows SmartScreen may show an unknown-publisher notice.

## Privacy
Both local services bind only to 127.0.0.1. MIDI and reference recordings are sent from the browser to the local computer bridge, not to a hosted inference server.

## Uninstall
Use Windows Settings > Apps > Installed apps > MAQAM Stream Sound Lab. The uninstaller stops the local services and removes installed program files. Downloaded model caches may remain under the user's Hugging Face cache.
