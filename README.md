# fluidsynth-mcp

English | [简体中文](./README_ZH.md)

A standalone, standard [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server built with Python (`mcp` SDK, `mido`) and **FluidSynth** for expressive multi-track MIDI composition and SoundFont (`.sf2` / `.sf3`) audio synthesis.

Compatible with any MCP-capable host or AI client (Antigravity, Claude Desktop, Cursor, Codex, etc.).

## Available MCP Tools

1. **`list_soundfonts()`**
   Lists all `.sf2` / `.sf3` files inside `SOUNDFONTS_DIR` along with sizes and the active default SoundFont.
2. **`list_gm_instruments(query="")`**
   Searches the 128 General MIDI Level 1 instrument programs (`0–127`) by name or category (Channel `9` is reserved for GM percussion).
3. **`list_soundfont_presets(soundfont="", query="", bank=None)`**
   Parses the SoundFont preset table (`phdr`) to discover extended banks and drum kits (e.g., Bank 8 mellow instruments, orchestral string sections, Bank 128 percussion kits).
4. **`compose_midi(output_path, tempo=72.0, tracks=..., time_signature=[4, 4], tempo_changes=None, ticks_per_beat=480)`**
   Composes a Type-1 multi-track MIDI file supporting `bank` (`CC0`), `program`, note names (`"D4"`, `"F#4"`, `"Bb3"`) or MIDI numbers (`0–127`), volume (`CC7`), pan (`CC10`), reverb/chorus sends (`CC91`/`CC93`), sustain/expression `control_changes` (`CC64`/`CC11`), and `tempo_changes`.
5. **`render_midi_to_audio(midi_path, output_path, soundfont="", ...)`**
   Renders a MIDI file through FluidSynth and optionally trims trailing silence, applies EBU R128 loudness normalization (`loudnorm`), adds tail fade-out, and exports `.wav` / `.mp3` via FFmpeg (outputs `.wav` directly when FFmpeg is not installed).
6. **`compose_and_render(...)`**
   Composes MIDI and immediately renders audio in one MCP tool call.

## Prerequisites & Setup

This repository distributes **source code only** and does not bundle FluidSynth binaries, FFmpeg, or third-party SoundFont files. Install the runtime dependencies from their official upstream releases:

1. **Install `uv`** (`>= 0.4`, Python `>= 3.11`):
   - Windows: `winget install --id=astral-sh.uv -e`
   - macOS / Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
2. **Install FluidSynth**:
   - Windows: download the official `win10-x64` release ZIP from [FluidSynth Releases](https://github.com/FluidSynth/fluidsynth/releases) and extract into `bin/fluidsynth/` (or add `fluidsynth.exe` to `PATH`).
   - macOS: `brew install fluid-synth`
   - Debian / Ubuntu: `sudo apt install fluidsynth`
3. **Add an Open-Source SoundFont**:
   Download a `.sf2` or `.sf3` SoundFont into `soundfonts/`, for example the MIT-licensed MuseScore General SoundFont:
   - Lightweight `.sf3` (~38 MB): `https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/MuseScore_General.sf3`
   - Lossless `.sf2` (~206 MB): `https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/MuseScore_General.sf2`
4. *(Optional)* **Install FFmpeg** on `PATH` if you need `.mp3` encoding and loudness normalization.

## Generic MCP Client Configuration

Add the following entry to your MCP client's server configuration (replacing `/path/to/fluidsynth-mcp` with your cloned directory):

```json
{
  "mcpServers": {
    "fluidsynth": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/fluidsynth-mcp",
        "run",
        "server.py"
      ]
    }
  }
}
```

### Environment Variables (Optional)

| Variable | Purpose | Default |
|---|---|---|
| `FLUIDSYNTH_BIN_DIR` | Directory scanned for `fluidsynth` binary | `./bin/fluidsynth` |
| `FLUIDSYNTH_SOUNDFONTS_DIR` | Directory containing `.sf2` / `.sf3` SoundFonts | `./soundfonts` |
| `FLUIDSYNTH_OUTPUT_DIR` | Output directory for rendered `.mid` / `.wav` / `.mp3` | `./output` |
| `FLUIDSYNTH_FFMPEG_PATH` | Explicit path to `ffmpeg` executable | Auto-detected from `PATH` |

## Demo

After placing a SoundFont in `soundfonts/` and ensuring FluidSynth is available:

```bash
uv run python compose_demo.py
```

## Third-Party Licenses & Copyright Notice

| Component | License | Source |
|---|---|---|
| `fluidsynth-mcp` (`server.py`, `compose_demo.py`) | **MIT** | This repository |
| `mcp`, `mido` (Python packages) | **MIT** | Installed via `uv` from PyPI |
| FluidSynth (external CLI binary) | **LGPL-2.1** | https://github.com/FluidSynth/fluidsynth |
| MuseScore General SoundFont | **MIT** | https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/ |
| FFmpeg (optional external CLI) | **LGPL / GPL** | https://ffmpeg.org/ |

If you supply your own `.sf2` / `.sf3` SoundFonts, please ensure their license permits your intended use.
