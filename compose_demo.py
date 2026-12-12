from __future__ import annotations

import asyncio
import json
import random
import shutil
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT_DIR = Path(__file__).resolve().parent
UV_EXE = shutil.which("uv") or "uv"


def _humanize_notes(
    notes: list[dict[str, Any]],
    rng: random.Random,
    time_jitter: float = 0.015,
    vel_jitter: int = 4,
) -> list[dict[str, Any]]:
    """Apply subtle organic timing and velocity micro-variations."""
    out: list[dict[str, Any]] = []
    for n in notes:
        sb = max(0.0, float(n["start_beat"]) + rng.uniform(-time_jitter, time_jitter))
        vel = max(18, min(115, int(n["velocity"]) + rng.randint(-vel_jitter, vel_jitter)))
        out.append(
            {
                "pitch": n["pitch"],
                "start_beat": round(sb, 4),
                "duration_beats": round(float(n["duration_beats"]), 4),
                "velocity": vel,
            }
        )
    return out


def _add_swell_cc(
    ccs: list[dict[str, Any]],
    start_beat: float,
    end_beat: float,
    peak: int = 104,
    floor: int = 52,
    steps: int = 8,
) -> None:
    """Create a smooth arch expression curve (CC11) over a beat span."""
    import math

    span = end_beat - start_beat
    if span <= 0:
        return
    for i in range(steps + 1):
        t = i / steps
        # Smooth raised sine arch: floor -> peak -> floor
        val = floor + (peak - floor) * math.sin(math.pi * t)
        ccs.append(
            {
                "cc": 11,
                "value": int(round(val)),
                "beat": round(start_beat + t * span, 3),
            }
        )


def build_moonlit_garden_spec() -> dict[str, Any]:
    """Build a 24-bar relaxing acoustic ambient piece in D Major (~72 BPM)."""
    rng = random.Random(20261127)

    # Harmonic skeleton across 24 bars (each bar = 4 beats, 96 beats total)
    # Voicings kept open and warm to avoid low-mid muddiness.
    bar_chords: list[dict[str, Any]] = [
        # Bars 1-4: Intro
        {"root": "D2", "cello": "D3", "piano": ["D3", "A3", "E4", "F#4", "A4", "C#5"], "guitar": ["D3", "A3", "D4", "F#4", "A4"], "pad": ["D3", "A3", "F#4", "C#5"], "strings": ["F#4", "A4", "C#5", "E5"]},
        {"root": "B1", "cello": "B2", "piano": ["B2", "F#3", "A3", "D4", "F#4", "A4"], "guitar": ["B2", "F#3", "B3", "D4", "F#4"], "pad": ["B2", "F#3", "D4", "A4"], "strings": ["F#4", "A4", "D5"]},
        {"root": "G2", "cello": "G2", "piano": ["G2", "D3", "F#3", "B3", "D4", "F#4"], "guitar": ["G2", "D3", "G3", "B3", "F#4"], "pad": ["G3", "D4", "F#4", "B4"], "strings": ["G4", "B4", "D5", "F#5"]},
        {"root": "A2", "cello": "A2", "piano": ["A2", "E3", "G3", "D4", "E4", "A4"], "guitar": ["A2", "E3", "A3", "D4", "E4"], "pad": ["A3", "E4", "G4", "C#5"], "strings": ["E4", "A4", "C#5", "G5"]},
        # Bars 5-8: Theme A1
        {"root": "D2", "cello": "D3", "piano": ["D3", "A3", "E4", "F#4", "A4", "C#5"], "guitar": ["D3", "A3", "D4", "F#4", "A4"], "pad": ["D3", "A3", "F#4", "C#5"], "strings": ["F#4", "A4", "C#5", "E5"]},
        {"root": "B1", "cello": "B2", "piano": ["B2", "F#3", "A3", "D4", "F#4", "A4"], "guitar": ["B2", "F#3", "B3", "D4", "F#4"], "pad": ["B2", "F#3", "D4", "A4"], "strings": ["F#4", "A4", "D5"]},
        {"root": "G2", "cello": "G2", "piano": ["G2", "D3", "F#3", "B3", "D4", "F#4"], "guitar": ["G2", "D3", "G3", "B3", "F#4"], "pad": ["G3", "D4", "F#4", "B4"], "strings": ["G4", "B4", "D5", "F#5"]},
        {"root": "A2", "cello": "A2", "piano": ["A2", "E3", "G3", "C#4", "E4", "A4"], "guitar": ["A2", "E3", "A3", "C#4", "E4"], "pad": ["A3", "E4", "C#5"], "strings": ["E4", "A4", "C#5"]},
        # Bars 9-12: Theme A2
        {"root": "D2", "cello": "D3", "piano": ["D3", "A3", "E4", "F#4", "A4", "C#5"], "guitar": ["D3", "A3", "D4", "F#4", "A4"], "pad": ["D3", "A3", "F#4", "C#5"], "strings": ["F#4", "A4", "C#5", "E5"]},
        {"root": "F#2", "cello": "F#2", "piano": ["F#2", "C#3", "E3", "A3", "C#4", "F#4"], "guitar": ["F#2", "C#3", "F#3", "A3", "E4"], "pad": ["F#3", "C#4", "A4", "E5"], "strings": ["A4", "C#5", "E5", "F#5"]},
        {"root": "G2", "cello": "E2", "piano": ["G2", "D3", "B3", "F#4", "E4", "B4"], "guitar": ["G2", "D3", "B3", "D4", "G4"], "pad": ["G3", "B3", "D4", "F#4"], "strings": ["G4", "B4", "D5", "F#5"]},
        {"root": "A2", "cello": "A2", "piano": ["A2", "E3", "G3", "D4", "E4", "C#5"], "guitar": ["A2", "E3", "A3", "D4", "E4"], "pad": ["A3", "E4", "G4", "C#5"], "strings": ["E4", "G4", "C#5", "E5"]},
        # Bars 13-16: Theme B1 (Warm Bloom)
        {"root": "E2", "cello": "E3", "piano": ["E3", "B3", "D4", "G4", "B4", "D5"], "guitar": ["E3", "B3", "E4", "G4", "B4"], "pad": ["E3", "B3", "G4", "D5"], "strings": ["G4", "B4", "D5", "F#5"]},
        {"root": "F#2", "cello": "F#3", "piano": ["F#2", "C#3", "E3", "A3", "C#4", "E4"], "guitar": ["F#2", "C#3", "F#3", "A3", "C#4"], "pad": ["F#3", "C#4", "A4", "E5"], "strings": ["A4", "C#5", "E5"]},
        {"root": "G2", "cello": "G3", "piano": ["G2", "D3", "F#3", "B3", "D4", "F#4"], "guitar": ["G2", "D3", "G3", "B3", "F#4"], "pad": ["G3", "D4", "B4", "F#5"], "strings": ["B4", "D5", "F#5", "A5"]},
        {"root": "A2", "cello": "A2", "piano": ["A2", "E3", "G3", "D4", "E4", "A4"], "guitar": ["A2", "E3", "A3", "D4", "E4"], "pad": ["A3", "E4", "G4", "C#5"], "strings": ["E4", "A4", "C#5", "E5"]},
        # Bars 17-20: Theme B2 (Emotional Peak -> Gentle Return)
        {"root": "B1", "cello": "B2", "piano": ["B2", "F#3", "A3", "D4", "F#4", "A4"], "guitar": ["B2", "F#3", "B3", "D4", "F#4"], "pad": ["B2", "F#3", "D4", "A4"], "strings": ["F#4", "B4", "D5", "A5"]},
        {"root": "F#2", "cello": "F#2", "piano": ["F#2", "C#3", "E3", "A3", "C#4", "F#4"], "guitar": ["F#2", "C#3", "F#3", "A3", "E4"], "pad": ["F#3", "C#4", "A4", "E5"], "strings": ["A4", "C#5", "E5"]},
        {"root": "G2", "cello": "E2", "piano": ["G2", "D3", "F#3", "B3", "D4", "G4"], "guitar": ["G2", "D3", "B3", "D4", "G4"], "pad": ["G3", "D4", "B4", "F#5"], "strings": ["G4", "B4", "D5", "F#5"]},
        {"root": "A2", "cello": "A2", "piano": ["A2", "E3", "G3", "C#4", "E4", "B4"], "guitar": ["A2", "E3", "A3", "C#4", "E4"], "pad": ["A3", "E4", "G4", "C#5"], "strings": ["E4", "G4", "C#5", "E5"]},
        # Bars 21-24: Outro & Ritardando
        {"root": "G2", "cello": "G2", "piano": ["G2", "D3", "F#3", "B3", "D4", "F#4"], "guitar": [], "pad": ["G3", "D4", "B4", "F#5"], "strings": []},
        {"root": "A2", "cello": "A2", "piano": ["A2", "E3", "G3", "C#4", "E4", "A4"], "guitar": [], "pad": ["A3", "E4", "G4", "C#5"], "strings": []},
        {"root": "D2", "cello": "D3", "piano": ["D3", "A3", "E4", "F#4", "A4", "C#5"], "guitar": [], "pad": ["D3", "A3", "E4", "F#4", "A4"], "strings": []},
        {"root": "D2", "cello": "", "piano": ["D3", "A3", "E4", "F#4"], "guitar": [], "pad": ["D3", "A3", "E4", "F#4"], "strings": []},
    ]

    piano_notes: list[dict[str, Any]] = []
    piano_ccs: list[dict[str, Any]] = [{"cc": 64, "value": 127, "beat": 0.02}]
    guitar_notes: list[dict[str, Any]] = []
    strings_notes: list[dict[str, Any]] = []
    strings_ccs: list[dict[str, Any]] = [{"cc": 11, "value": 45, "beat": 47.5}]
    pad_notes: list[dict[str, Any]] = []
    pad_ccs: list[dict[str, Any]] = [{"cc": 11, "value": 24, "beat": 0.0}]
    flute_notes: list[dict[str, Any]] = []
    flute_ccs: list[dict[str, Any]] = [{"cc": 11, "value": 60, "beat": 47.5}]
    cello_notes: list[dict[str, Any]] = []
    cello_ccs: list[dict[str, Any]] = [{"cc": 11, "value": 58, "beat": 15.5}]
    harp_notes: list[dict[str, Any]] = []

    # 1. Piano Left-Hand Flowing Arpeggios + Clean CC64 Sustain Releases per bar
    arp_pattern = [0, 1, 2, 4, 3, 2, 5, 4]  # gentle 8th-note rocking pattern
    for bar, ch in enumerate(bar_chords):
        b0 = bar * 4.0
        if bar > 0:
            # Release sustain just before bar boundary, press right after root note
            piano_ccs.append({"cc": 64, "value": 0, "beat": round(b0 - 0.06, 3)})
            piano_ccs.append({"cc": 64, "value": 127, "beat": round(b0 + 0.05, 3)})

        voicing = ch["piano"]
        base_vel = 42 if bar < 4 else (50 if bar < 20 else 38)
        if bar < 22:
            for step_idx, v_idx in enumerate(arp_pattern):
                # Subtle swell across the bar
                vel = base_vel + (6 if step_idx in (0, 3, 6) else 0)
                piano_notes.append(
                    {
                        "pitch": voicing[v_idx % len(voicing)],
                        "start_beat": b0 + step_idx * 0.5,
                        "duration_beats": 1.6 if step_idx == 0 else 0.85,
                        "velocity": vel,
                    }
                )
        elif bar == 22:
            # Slowing down in bar 23: wide rolled Dmaj9 chord
            for i, p in enumerate(voicing):
                piano_notes.append(
                    {
                        "pitch": p,
                        "start_beat": b0 + i * 0.14,
                        "duration_beats": 4.2 - i * 0.14,
                        "velocity": 48 - i * 2,
                    }
                )
        else:
            # Final bar: delicate high resolution notes
            for i, p in enumerate(["D3", "A3", "E4", "F#4", "A4", "E5"]):
                piano_notes.append(
                    {
                        "pitch": p,
                        "start_beat": b0 + i * 0.22,
                        "duration_beats": 4.2 - i * 0.2,
                        "velocity": max(28, 46 - i * 3),
                    }
                )

    piano_ccs.append({"cc": 64, "value": 0, "beat": 95.85})

    # 2. Piano Lyrical Melody (Theme A: Bars 5-12, plus gentle echo in Bars 21-22)
    piano_melody: list[tuple[str, float, float, int]] = [
        # Bar 5-6 (Dmaj7 -> Bm7)
        ("A4", 16.0, 1.5, 66), ("B4", 17.5, 0.5, 62), ("A4", 18.0, 1.0, 68), ("F#4", 19.0, 1.0, 62),
        ("D5", 20.0, 1.5, 72), ("C#5", 21.5, 0.5, 66), ("B4", 22.0, 1.5, 64), ("A4", 23.5, 0.5, 58),
        # Bar 7-8 (Gmaj7 -> A)
        ("F#4", 24.0, 1.5, 64), ("G4", 25.5, 0.5, 60), ("A4", 26.0, 1.5, 68), ("B4", 27.5, 0.5, 62),
        ("E4", 28.0, 2.5, 62), ("F#4", 30.5, 1.0, 58),
        # Bar 9-10 (Dmaj7 -> F#m7)
        ("A4", 32.0, 1.0, 68), ("D5", 33.0, 1.0, 72), ("E5", 34.0, 1.5, 76), ("D5", 35.5, 0.5, 68),
        ("C#5", 36.0, 1.5, 72), ("B4", 37.5, 0.5, 64), ("A4", 38.0, 1.5, 66), ("F#4", 39.5, 0.5, 60),
        # Bar 11-12 (Gmaj7/Em7 -> A7sus4)
        ("G4", 40.0, 1.0, 64), ("B4", 41.0, 1.0, 68), ("D5", 42.0, 1.5, 72), ("C#5", 43.5, 0.5, 64),
        ("B4", 44.0, 1.5, 62), ("A4", 45.5, 2.0, 60),
        # Subtle counter-chimes during Theme B (Bars 13-20, sparse)
        ("F#5", 52.0, 1.5, 56), ("E5", 54.0, 1.5, 52),
        ("A5", 68.0, 1.5, 56), ("F#5", 70.0, 2.0, 52),
        # Outro tender melody (Bars 21-22)
        ("B4", 80.0, 1.5, 58), ("A4", 81.5, 0.5, 54), ("F#4", 82.0, 2.0, 54),
        ("E4", 84.0, 2.0, 52), ("F#4", 86.0, 1.5, 48),
    ]
    for p, sb, dur, vel in piano_melody:
        piano_notes.append({"pitch": p, "start_beat": sb, "duration_beats": dur, "velocity": vel})

    # 3. Nylon Acoustic Guitar (Bars 5-20): delicate fingerpicking
    guitar_pattern = [0, 2, 3, 4, 1, 3, 2, 4]
    for bar in range(4, 20):
        b0 = bar * 4.0
        voicing = bar_chords[bar]["guitar"]
        for step_idx, g_idx in enumerate(guitar_pattern):
            vel = 48 if step_idx == 0 else (44 if step_idx % 2 == 0 else 39)
            guitar_notes.append(
                {
                    "pitch": voicing[g_idx % len(voicing)],
                    "start_beat": b0 + step_idx * 0.5,
                    "duration_beats": 1.1 if step_idx == 0 else 0.75,
                    "velocity": vel,
                }
            )

    # 4. Cello (Bars 5-21): warm bowed harmonic bass
    for bar in range(4, 21):
        b0 = bar * 4.0
        root_note = bar_chords[bar]["cello"]
        if not root_note:
            continue
        cello_notes.append(
            {
                "pitch": root_note,
                "start_beat": b0 + 0.04,
                "duration_beats": 3.85,
                "velocity": 64 if bar < 12 else 72,
            }
        )
        _add_swell_cc(cello_ccs, b0, b0 + 3.9, peak=102, floor=62, steps=6)

    # 5. Warm Pad (Bars 1-4 soft intro bed, Bars 13-24 atmospheric glow)
    for bar in range(0, 4):
        b0 = bar * 4.0
        for p in bar_chords[bar]["pad"]:
            pad_notes.append({"pitch": p, "start_beat": b0, "duration_beats": 3.95, "velocity": 42})
        _add_swell_cc(pad_ccs, b0, b0 + 3.95, peak=68, floor=30, steps=6)

    for bar in range(12, 24):
        b0 = bar * 4.0
        vel = 46 if bar < 20 else max(26, 44 - (bar - 20) * 5)
        for p in bar_chords[bar]["pad"]:
            pad_notes.append({"pitch": p, "start_beat": b0, "duration_beats": 3.95, "velocity": vel})
        peak = 88 if bar < 20 else max(34, 72 - (bar - 20) * 14)
        floor = 44 if bar < 20 else 20
        _add_swell_cc(pad_ccs, b0, b0 + 3.95, peak=peak, floor=floor, steps=6)

    # 6. String Ensemble 1 (Bars 13-20): lush breathing sustained chords
    for bar in range(12, 20):
        b0 = bar * 4.0
        for p in bar_chords[bar]["strings"]:
            strings_notes.append(
                {
                    "pitch": p,
                    "start_beat": b0 + 0.03,
                    "duration_beats": 3.92,
                    "velocity": 62,
                }
            )
        _add_swell_cc(strings_ccs, b0, b0 + 3.9, peak=108, floor=54, steps=8)

    # 7. Flute (Bars 13-20): expressive, airy Theme B melody with breath phrases
    flute_melody: list[tuple[str, float, float, int]] = [
        # Bar 13-14 (Em7 -> F#m7)
        ("B4", 48.0, 1.5, 68), ("D5", 49.5, 0.5, 72), ("E5", 50.0, 1.5, 76), ("F#5", 51.5, 0.5, 74),
        ("E5", 52.0, 1.5, 74), ("C#5", 53.5, 0.5, 68), ("A4", 54.0, 1.6, 64),
        # Bar 15-16 (Gmaj7 -> A)
        ("B4", 56.0, 1.0, 68), ("D5", 57.0, 1.0, 74), ("F#5", 58.0, 1.5, 80), ("E5", 59.5, 0.5, 72),
        ("D5", 60.0, 1.5, 72), ("C#5", 61.5, 2.0, 66),
        # Bar 17-18 (Bm7 -> F#m7)
        ("D5", 64.0, 1.5, 74), ("E5", 65.5, 0.5, 76), ("F#5", 66.0, 1.5, 82), ("A5", 67.5, 0.5, 78),
        ("F#5", 68.0, 1.5, 76), ("E5", 69.5, 0.5, 70), ("C#5", 70.0, 1.6, 66),
        # Bar 19-20 (Gmaj7 -> A9)
        ("B4", 72.0, 1.0, 68), ("D5", 73.0, 1.0, 74), ("F#5", 74.0, 1.5, 78), ("E5", 75.5, 0.5, 70),
        ("D5", 76.0, 1.5, 68), ("C#5", 77.5, 2.2, 62),
    ]
    for p, sb, dur, vel in flute_melody:
        flute_notes.append({"pitch": p, "start_beat": sb, "duration_beats": dur, "velocity": vel})
    for bar in range(12, 20, 2):
        _add_swell_cc(flute_ccs, bar * 4.0, (bar + 2) * 4.0 - 0.1, peak=110, floor=62, steps=10)

    # 8. Orchestral Harp (shimmering rising arpeggios at key structural transitions)
    harp_runs: list[tuple[float, list[str], int]] = [
        (15.2, ["D4", "E4", "F#4", "A4", "C#5", "E5", "F#5"], 54),
        (31.2, ["A3", "B3", "D4", "E4", "F#4", "A4", "D5"], 56),
        (47.2, ["E4", "G4", "A4", "B4", "D5", "F#5"], 58),
        (63.2, ["B3", "D4", "F#4", "A4", "B4", "D5", "F#5"], 60),
        (79.2, ["G3", "B3", "D4", "F#4", "A4", "B4", "D5"], 56),
        (87.2, ["D4", "E4", "F#4", "A4", "C#5", "E5", "F#5", "A5"], 54),
        (93.5, ["D4", "E4", "F#4", "A4", "D5", "E5", "F#5"], 44),
    ]
    for start_b, pitches, base_v in harp_runs:
        for i, p in enumerate(pitches):
            harp_notes.append(
                {
                    "pitch": p,
                    "start_beat": round(start_b + i * 0.085, 4),
                    "duration_beats": 2.4,
                    "velocity": max(30, base_v - abs(i - 3) * 2),
                }
            )

    return {
        "name": "moonlit_garden",
        "tempo": 72.0,
        "time_signature": [4, 4],
        "tempo_changes": [
            {"beat": 80.0, "bpm": 68.0},
            {"beat": 84.0, "bpm": 64.0},
            {"beat": 88.0, "bpm": 58.0},
            {"beat": 92.0, "bpm": 52.0},
        ],
        "export_wav": True,
        "export_mp3": True,
        "gain": 0.65,
        "reverb": True,
        "reverb_room_size": 0.74,
        "reverb_damp": 0.45,
        "reverb_width": 0.85,
        "reverb_level": 0.58,
        "chorus": True,
        "chorus_level": 0.35,
        "normalize": True,
        "tail_fade_seconds": 2.5,
        "tracks": [
            {
                "name": "Acoustic Grand Piano",
                "channel": 0,
                "program": 0,
                "volume": 96,
                "pan": 60,
                "reverb_send": 68,
                "chorus_send": 12,
                "notes": _humanize_notes(piano_notes, rng, time_jitter=0.015, vel_jitter=4),
                "control_changes": piano_ccs,
            },
            {
                "name": "Nylon Acoustic Guitar",
                "channel": 1,
                "program": 24,
                "volume": 78,
                "pan": 42,
                "reverb_send": 58,
                "chorus_send": 15,
                "notes": _humanize_notes(guitar_notes, rng, time_jitter=0.014, vel_jitter=4),
            },
            {
                "name": "String Ensemble 1",
                "channel": 2,
                "program": 48,
                "volume": 70,
                "pan": 78,
                "reverb_send": 82,
                "chorus_send": 35,
                "notes": _humanize_notes(strings_notes, rng, time_jitter=0.02, vel_jitter=3),
                "control_changes": strings_ccs,
            },
            {
                "name": "Warm Pad",
                "channel": 3,
                "program": 89,
                "volume": 50,
                "pan": 64,
                "reverb_send": 90,
                "chorus_send": 45,
                "notes": pad_notes,
                "control_changes": pad_ccs,
            },
            {
                "name": "Flute",
                "channel": 4,
                "program": 73,
                "volume": 80,
                "pan": 86,
                "reverb_send": 76,
                "chorus_send": 22,
                "notes": _humanize_notes(flute_notes, rng, time_jitter=0.018, vel_jitter=4),
                "control_changes": flute_ccs,
            },
            {
                "name": "Cello",
                "channel": 5,
                "program": 42,
                "volume": 76,
                "pan": 52,
                "reverb_send": 65,
                "chorus_send": 18,
                "notes": _humanize_notes(cello_notes, rng, time_jitter=0.018, vel_jitter=3),
                "control_changes": cello_ccs,
            },
            {
                "name": "Orchestral Harp",
                "channel": 6,
                "program": 46,
                "volume": 72,
                "pan": 98,
                "reverb_send": 86,
                "chorus_send": 24,
                "notes": _humanize_notes(harp_notes, rng, time_jitter=0.008, vel_jitter=3),
            },
        ],
    }


async def run_mcp_verification() -> None:
    server_params = StdioServerParameters(
        command=UV_EXE,
        args=["--directory", str(PROJECT_DIR), "run", "server.py"],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            init_result = await session.initialize()
            s_info = getattr(init_result, "server_info", None) or getattr(init_result, "serverInfo", None)
            print(f"[MCP INIT] Server: {s_info.name} v{s_info.version}")

            tools_result = await session.list_tools()
            tool_names = [t.name for t in tools_result.tools]
            print(f"[MCP TOOLS] ({len(tool_names)}): {tool_names}")

            sf_res = await session.call_tool("list_soundfonts", {})
            sf_text = sf_res.content[0].text if sf_res.content else "{}"
            print(f"[SOUNDFONTS] {sf_text}")

            gm_res = await session.call_tool("list_gm_instruments", {"query": "Flute"})
            gm_text = gm_res.content[0].text if gm_res.content else "{}"
            print(f"[GM QUERY 'Flute'] {gm_text}")

            spec = build_moonlit_garden_spec()
            print("[COMPOSE & RENDER] Sending moonlit_garden to FluidSynth MCP...")
            render_res = await session.call_tool("compose_and_render", spec)
            is_err = getattr(render_res, "is_error", getattr(render_res, "isError", False))
            render_text = render_res.content[0].text if render_res.content else "{}"
            if is_err:
                raise RuntimeError(f"Tool error: {render_text}")
            parsed = json.loads(render_text)
            print(json.dumps(parsed, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(run_mcp_verification())
