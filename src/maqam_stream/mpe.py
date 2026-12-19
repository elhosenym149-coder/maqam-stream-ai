"""MIDI 1.0 MPE channel-per-note renderer for simultaneous microtonal events.

This implements an explicit lower-zone member-channel strategy. It preserves
cents offsets using per-note pitch bends and fails if channel capacity or bend
range is insufficient. DAW/device compatibility still requires audition.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .midi import MidiEvent, _chunk, _vlq
from .performance import PerformanceEvent


@dataclass(frozen=True)
class MPEAssignment:
    event_id: str
    channel: int
    midi_note: int
    pitch_bend: int


class MPETrack:
    """One logical instrument part distributed over MPE member channels."""

    def __init__(
        self,
        name: str,
        *,
        member_channels: tuple[int, ...] = tuple(range(1, 16)),
        pitch_bend_range_cents: int = 200,
        master_channel: int = 0,
    ) -> None:
        if not name.strip():
            raise ValueError("MPE track name is required")
        if not member_channels or len(set(member_channels)) != len(member_channels):
            raise ValueError("MPE member channels must be non-empty and unique")
        if any(type(channel) is not int or not 1 <= channel <= 15 for channel in member_channels):
            raise ValueError("MPE member channels must be MIDI channels 2..16")
        if type(master_channel) is not int or master_channel not in {0, 15}:
            raise ValueError("MPE master_channel must be channel 1 (lower zone) or channel 16 (upper zone)")
        expected = (
            tuple(range(1, len(member_channels) + 1))
            if master_channel == 0
            else tuple(range(15 - len(member_channels), 15))
        )
        if tuple(member_channels) != expected:
            zone = "lower" if master_channel == 0 else "upper"
            raise ValueError(f"MPE {zone}-zone member channels must be contiguous next to the master channel")
        if type(pitch_bend_range_cents) is not int or pitch_bend_range_cents <= 0:
            raise ValueError("pitch_bend_range_cents must be a positive integer")
        if pitch_bend_range_cents > 12799:
            raise ValueError("pitch bend range exceeds MIDI RPN sensitivity limits")
        self.name = name
        self.member_channels = tuple(member_channels)
        self.pitch_bend_range_cents = pitch_bend_range_cents
        self.master_channel = master_channel
        self.assignments: tuple[MPEAssignment, ...] = ()
        self._rendered: bytes | None = None

    @staticmethod
    def _cc(channel: int, controller: int, value: int) -> bytes:
        return bytes((0xB0 | channel, controller, value))

    @staticmethod
    def _bend(channel: int, value: int) -> bytes:
        return bytes((0xE0 | channel, value & 0x7F, (value >> 7) & 0x7F))

    def render_events(self, events: Iterable[PerformanceEvent]) -> bytes:
        ordered = tuple(sorted(events, key=lambda item: (item.start_tick, item.event_id)))
        if len({event.event_id for event in ordered}) != len(ordered):
            raise ValueError("MPE event IDs must be unique")
        active_until: dict[int, int] = {channel: 0 for channel in self.member_channels}
        midi_events: list[MidiEvent] = []
        assignments: list[MPEAssignment] = []

        name = self.name.encode("utf-8")
        midi_events.append(MidiEvent(0, 0, b"\xff\x03" + _vlq(len(name)) + name))

        # Configure the selected lower- or upper-zone master channel.
        master = self.master_channel
        midi_events.extend((
            MidiEvent(0, 0, self._cc(master, 101, 0)),
            MidiEvent(0, 0, self._cc(master, 100, 6)),
            MidiEvent(0, 0, self._cc(master, 6, len(self.member_channels))),
            MidiEvent(0, 0, self._cc(master, 101, 127)),
            MidiEvent(0, 0, self._cc(master, 100, 127)),
        ))

        semitones, cents = divmod(self.pitch_bend_range_cents, 100)
        for channel in self.member_channels:
            for controller, value in (
                (101, 0), (100, 0), (6, semitones), (38, cents), (101, 127), (100, 127)
            ):
                midi_events.append(MidiEvent(0, 0, self._cc(channel, controller, value)))

        for event in ordered:
            if type(event.start_tick) is not int or event.start_tick < 0:
                raise ValueError("MPE event start_tick must be non-negative")
            if type(event.duration_ticks) is not int or event.duration_ticks <= 0:
                raise ValueError("MPE event duration_ticks must be positive")
            if type(event.pitch_cents) is not int or not 0 <= event.pitch_cents <= 12700:
                raise ValueError("MPE pitch_cents must be an integer within MIDI pitch range")
            if type(event.velocity) is not int or not 1 <= event.velocity <= 127:
                raise ValueError("MPE velocity must be in [1, 127]")

            channel = next(
                (candidate for candidate in self.member_channels
                 if active_until[candidate] <= event.start_tick),
                None,
            )
            if channel is None:
                raise ValueError(
                    f"MPE member-channel capacity exceeded at tick {event.start_tick}; "
                    f"available channels: {len(self.member_channels)}"
                )

            note = round(event.pitch_cents / 100)
            offset = event.pitch_cents - note * 100
            if abs(offset) > self.pitch_bend_range_cents:
                raise ValueError(
                    f"event {event.event_id!r} pitch offset {offset} cents exceeds "
                    f"configured MPE bend range ±{self.pitch_bend_range_cents}"
                )
            if not 0 <= note <= 127:
                raise ValueError(f"event {event.event_id!r} maps outside MIDI note range")
            bend = max(0, min(
                16383,
                8192 + round(offset / self.pitch_bend_range_cents * 8192),
            ))
            end = event.start_tick + event.duration_ticks
            active_until[channel] = end
            assignments.append(MPEAssignment(event.event_id, channel, note, bend))
            midi_events.append(MidiEvent(event.start_tick, 2, self._bend(channel, bend)))
            midi_events.append(MidiEvent(event.start_tick, 3, bytes((0x90 | channel, note, event.velocity))))
            midi_events.append(MidiEvent(end, 1, bytes((0x80 | channel, note, 0))))
            midi_events.append(MidiEvent(end, 2, self._bend(channel, 8192)))

        self.assignments = tuple(assignments)
        midi_events.sort(key=lambda item: (item.tick, item.priority))
        payload = bytearray()
        previous_tick = 0
        for event in midi_events:
            payload.extend(_vlq(event.tick - previous_tick))
            payload.extend(event.data)
            previous_tick = event.tick
        payload.extend(b"\x00\xff\x2f\x00")
        self._rendered = _chunk(b"MTrk", bytes(payload))
        return self._rendered

    def render(self) -> bytes:
        if self._rendered is None:
            raise RuntimeError("call render_events before passing this MPETrack to build_midi")
        return self._rendered
