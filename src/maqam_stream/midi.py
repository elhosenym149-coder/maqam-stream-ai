"""Minimal Standard MIDI File Type 1 writer (no third-party dependencies)."""
from dataclasses import dataclass
from pathlib import Path
import struct


def _vlq(value: int) -> bytes:
    if value < 0:
        raise ValueError("MIDI delta time cannot be negative")
    buffer = value & 0x7F
    out = bytearray()
    while (value := value >> 7):
        buffer <<= 8
        buffer |= ((value & 0x7F) | 0x80)
    while True:
        out.append(buffer & 0xFF)
        if buffer & 0x80:
            buffer >>= 8
        else:
            break
    return bytes(out)


def _chunk(kind: bytes, payload: bytes) -> bytes:
    return kind + struct.pack(">I", len(payload)) + payload


@dataclass(frozen=True)
class MidiEvent:
    tick: int
    priority: int
    data: bytes


class MidiTrack:
    def __init__(self, name: str, channel: int):
        self.name = name
        self.channel = channel
        self.events: list[MidiEvent] = []

    def add(self, tick: int, data: bytes, priority: int = 2) -> None:
        self.events.append(MidiEvent(max(0, int(tick)), priority, data))

    def control_change(self, tick: int, controller: int, value: int) -> None:
        self.add(tick, bytes((0xB0 | self.channel, controller & 0x7F, value & 0x7F)), 0)

    def configure_pitch_bend_range(self, semitones: int = 2, cents: int = 0) -> None:
        # RPN 0,0 = pitch-bend sensitivity. Explicitly set ±2 semitones;
        # relying on a receiver's default would make microtonal output ambiguous.
        self.control_change(0, 101, 0)  # RPN MSB
        self.control_change(0, 100, 0)  # RPN LSB
        self.control_change(0, 6, semitones)  # Data Entry MSB
        self.control_change(0, 38, cents)  # Data Entry LSB
        self.control_change(0, 101, 127)  # deselect RPN
        self.control_change(0, 100, 127)

    def note(self, start: int, duration: int, note: int, velocity: int = 90) -> None:
        ch = self.channel
        self.add(start, bytes((0x90 | ch, max(0, min(127, note)), max(1, min(127, velocity)))), 3)
        self.add(start + max(1, duration), bytes((0x80 | ch, max(0, min(127, note)), 0)), 1)

    def pitch_bend(self, tick: int, value: int) -> None:
        value = max(0, min(16383, int(value)))
        self.add(tick, bytes((0xE0 | self.channel, value & 0x7F, (value >> 7) & 0x7F)), 2)

    def render(self) -> bytes:
        name = self.name.encode("utf-8")
        events = [MidiEvent(0, 0, b"\xff\x03" + _vlq(len(name)) + name), *self.events]
        events.sort(key=lambda e: (e.tick, e.priority))
        payload = bytearray()
        previous = 0
        for event in events:
            payload.extend(_vlq(event.tick - previous))
            payload.extend(event.data)
            previous = event.tick
        payload.extend(b"\x00\xff\x2f\x00")
        return _chunk(b"MTrk", bytes(payload))


def build_midi(tracks: list[MidiTrack], tempo_bpm: int, numerator: int, denominator: int, ppq: int = 480) -> bytes:
    tempo = round(60_000_000 / tempo_bpm)
    meta = bytearray()
    meta.extend(b"\x00\xff\x51\x03" + tempo.to_bytes(3, "big"))
    dd = {1: 0, 2: 1, 4: 2, 8: 3, 16: 4}[denominator]
    meta.extend(b"\x00\xff\x58\x04" + bytes((numerator, dd, 24, 8)))
    meta.extend(b"\x00\xff\x2f\x00")
    chunks = [_chunk(b"MTrk", bytes(meta))]
    chunks.extend(track.render() for track in tracks)
    header = b"MThd" + struct.pack(">IHHH", 6, 1, len(chunks), ppq)
    return header + b"".join(chunks)


def write_midi(path: str | Path, tracks: list[MidiTrack], tempo_bpm: int, numerator: int, denominator: int) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(build_midi(tracks, tempo_bpm, numerator, denominator))
