"""Local LiveSynth bridge for MAQAM Stream Sound Lab.

The neural model runs on the user's own machine. The browser talks to this
service over localhost; no remote inference endpoint is involved.
"""
from __future__ import annotations

import io
import os
import tempfile
from pathlib import Path
from typing import Optional

import soundfile as sf
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

app = FastAPI(title="MAQAM Stream · LiveSynth Local Bridge", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://elhosenym149-coder.github.io",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

_synth = None


def get_synth():
    global _synth
    if _synth is None:
        try:
            from livesynth import LiveSynth
            _synth = LiveSynth.from_pretrained()
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail=(
                    "LiveSynth could not load. Check Python 3.10–3.12, "
                    "supported NVIDIA CUDA or Apple Silicon hardware, and "
                    f"model download access. Details: {exc}"
                ),
            ) from exc
    return _synth


@app.get("/api/health")
def health():
    return {
        "service": "maqam-stream-livesynth",
        "status": "online",
        "model_loaded": _synth is not None,
        "device": str(getattr(_synth, "device", "not loaded")),
    }


@app.get("/api/presets")
def presets():
    synth = get_synth()
    return {
        "presets": list(synth.presets),
        "device": str(getattr(synth, "device", "local")),
        "sample_rate": int(synth.sample_rate),
        "model": "LiveSynth",
        "license": "MIT",
    }


@app.post("/api/render")
async def render_midi(
    midi: UploadFile = File(...),
    prompt: Optional[str] = Form(default=None),
    preset: Optional[str] = Form(default=None),
    reference: Optional[UploadFile] = File(default=None),
):
    filename = (midi.filename or "performance.mid").lower()
    if not filename.endswith((".mid", ".midi")):
        raise HTTPException(status_code=400, detail="Upload a .mid or .midi file.")
    midi_bytes = await midi.read()
    if not midi_bytes or len(midi_bytes) > 20 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="MIDI must be non-empty and no larger than 20 MB.")
    ref_bytes = await reference.read() if reference is not None else None
    if ref_bytes is not None and (not ref_bytes or len(ref_bytes) > 30 * 1024 * 1024):
        raise HTTPException(status_code=400, detail="Reference audio must be non-empty and no larger than 30 MB.")

    synth = get_synth()
    try:
        if prompt and prompt.strip():
            timbre = synth.embed_text(prompt.strip())
        elif ref_bytes is not None:
            suffix = Path(reference.filename or "reference.wav").suffix or ".wav"
            with tempfile.NamedTemporaryFile(suffix=suffix) as ref_file:
                ref_file.write(ref_bytes)
                ref_file.flush()
                timbre = synth.embed_audio(ref_file.name)
        elif preset:
            if preset not in synth.presets:
                raise HTTPException(status_code=400, detail="Unknown LiveSynth preset.")
            timbre = preset
        else:
            timbre = synth.presets[0]

        with tempfile.NamedTemporaryFile(suffix=".mid") as midi_file:
            midi_file.write(midi_bytes)
            midi_file.flush()
            audio = synth.render(midi_file.name, timbre, seed=0)

        wav_buffer = io.BytesIO()
        sf.write(wav_buffer, audio, synth.sample_rate, format="WAV", subtype="PCM_16")
        wav_buffer.seek(0)
        return StreamingResponse(
            wav_buffer,
            media_type="audio/wav",
            headers={"Content-Disposition": 'attachment; filename="maqam-livesynth-render.wav"'},
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"LiveSynth rendering failed: {exc}") from exc
