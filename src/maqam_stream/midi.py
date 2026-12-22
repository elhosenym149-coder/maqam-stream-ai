"""Strict Standard MIDI File Type 1 writer (no third-party dependencies)."""
from dataclasses import dataclass
from pathlib import Path
import struct


_MAX_VLQ = 0x0FFFFFFF
_TIME_SIGNATURE_DENOMINATORS = {1: 0, 2: 1, 4: 2, 8: 3, 16: 4, 32: 5}


def _vlq(value: int) -> bytes:
    if type(value) is not int or not 0 <= value <= _MAX_VLQ:
        raise ValueError(f"MIDI delta time must be an integer in [0, {_MAX_VLQ}]")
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
    if not isinstance(kind, bytes) or len(kind) != 4:
        raise ValueError("MIDI chunk kind must contain exactly four bytes")
    if len(payload) > 0xFFFFFFFF:
        raise ValueError("MIDI chunk exceeds the 32-bit chunk-size limit")
    return kind + struct.pack(">I", len(payload)) + payload


@dataclass(frozen=True)
class MidiEvent:
    tick: int
    priority: int
    data: bytes


class MidiTrack:
    def __init__(self, name: str, channel: int):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("MIDI track name is required")
        if type(channel) is not int or not 0 <= channel <= 15:
            raise ValueError("MIDI channel must be an integer in [0, 15]")
        self.name = name
        self.channel = channel
        self.events: list[MidiEvent] = []

    def add(self, tick: int, data: bytes, priority: int = 2) -> None:
        if type(tick) is not int or tick < 0:
            raise ValueError("MIDI event tick must be a non-negative integer")
        if type(priority) is not int:
            raise ValueError("MIDI event priority must be an integer")
        if not isinstance(data, bytes) or not data:
            raise ValueError("MIDI event data must be non-empty bytes")
        self.events.append(MidiEvent(tick, priority, data))

    def control_change(self, tick: int, controller: int, value: int) -> None:
        if type(controller) is not int or not 0 <= controller <= 127:
            raise ValueError("MIDI controller must be an integer in [0, 127]")
        if type(value) is not int or not 0 <= value <= 127:
            raise ValueError("MIDI control value must be an integer in [0, 127]")
        self.add(tick, bytes((0xB0 | self.channel, controller, value)), 0)

    def configure_pitch_bend_range(self, semitones: int = 2, cents: int = 0) -> None:
        if type(semitones) is not int or not 0 <= semitones <= 127:
            raise ValueError("pitch-bend semitones must be an integer in [0, 127]")
        if type(cents) is not int or not 0 <= cents <= 99:
            raise ValueError("pitch-bend cents must be an integer in [0, 99]")
        # RPN 0,0 = pitch-bend sensitivity. Explicitly set the receiver range.
        self.control_change(0, 101, 0)  # RPN MSB
        self.control_change(0, 100, 0)  # RPN LSB
        self.control_change(0, 6, semitones)  # Data Entry MSB
        self.control_change(0, 38, cents)  # Data Entry LSB
        self.control_change(0, 101, 127)  # deselect RPN
        self.control_change(0, 100, 127)

    def note(self, start: int, duration: int, note: int, velocity: int = 90) -> None:
        if type(start) is not int or start < 0:
            raise ValueError("MIDI note start must be a non-negative integer tick")
        if type(duration) is not int or duration <= 0:
            raise ValueError("MIDI note duration must be a positive integer tick count")
        if type(note) is not int or not 0 <= note <= 127:
            raise ValueError("MIDI note number must be an integer in [0, 127]")
        if type(velocity) is not int or not 1 <= velocity <= 127:
            raise ValueError("MIDI note velocity must be an integer in [1, 127]")
        self.add(start, bytes((0x90 | self.channel, note, velocity)), 3)
        self.add(start + duration, bytes((0x80 | self.channel, note, 0)), 1)

    def pitch_bend(self, tick: int, value: int) -> None:
        if type(value) is not int or not 0 <= value <= 16383:
            raise ValueError("MIDI pitch bend must be an integer in [0, 16383]")
        self.add(tick, bytes((0xE0 | self.channel, value & 0x7F, (value >> 7) & 0x7F)), 2)

    def render(self) -> bytes:
        name = self.name.encode("utf-8")
        events = [MidiEvent(0, 0, b"\xff\x03" + _vlq(len(name)) + name), *self.events]
        events.sort(key=lambda e: (e.tick, e.priority))
        payload = bytearray()
        previous = 0
        for event in events:
            if type(event.tick) is not int or event.tick < previous:
                raise ValueError("MIDI events must have non-negative, sortable integer ticks")
            payload.extend(_vlq(event.tick - previous))
            payload.extend(event.data)
            previous = event.tick
        payload.extend(b"\x00\xff\x2f\x00")
        return _chunk(b"MTrk", bytes(payload))


def build_midi(
    tracks: list[MidiTrack], tempo_bpm: int, numerator: int,
    denominator: int, ppq: int = 480,
) -> bytes:
    if not isinstance(tracks, list) or not tracks:
        raise ValueError("MIDI Type 1 output requires at least one instrument track")
    if len(tracks) > 0xFFFF - 1:
        raise ValueError("MIDI file contains too many tracks")
    if type(tempo_bpm) is not int or not 4 <= tempo_bpm <= 1000:
        raise ValueError("tempo_bpm must be an integer in [4, 1000]")
    if type(numerator) is not int or not 1 <= numerator <= 255:
        raise ValueError("time-signature numerator must be an integer in [1, 255]")
    if type(denominator) is not int or denominator not in _TIME_SIGNATURE_DENOMINATORS:
        raise ValueError("time-signature denominator must be one of 1, 2, 4, 8, 16, or 32")
    if type(ppq) is not int or not 1 <= ppq <= 0x7FFF:
        raise ValueError("PPQ resolution must be an integer in [1, 32767]")
    if any(not callable(getattr(track, "render", None)) for track in tracks):
        raise ValueError("every MIDI track must provide a render() method")

    tempo = round(60_000_000 / tempo_bpm)
    meta = bytearray()
    meta.extend(b"\x00\xff\x51\x03" + tempo.to_bytes(3, "big"))
    dd = _TIME_SIGNATURE_DENOMINATORS[denominator]
    meta.extend(b"\x00\xff\x58\x04" + bytes((numerator, dd, 24, 8)))
    meta.extend(b"\x00\xff\x2f\x00")
    chunks = [_chunk(b"MTrk", bytes(meta))]
    for track in tracks:
        rendered = track.render()
        if not isinstance(rendered, bytes) or not rendered.startswith(b"MTrk"):
            raise ValueError("track renderer must return a valid MTrk chunk")
        chunks.append(rendered)
    header = b"MThd" + struct.pack(">IHHH", 6, 1, len(chunks), ppq)
    return header + b"".join(chunks)


def write_midi(
    path: str | Path, tracks: list[MidiTrack], tempo_bpm: int,
    numerator: int, denominator: int,
) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(build_midi(tracks, tempo_bpm, numerator, denominator))
