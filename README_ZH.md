# fluidsynth-mcp

[English](./README.md) | 简体中文

一个独立、标准的 [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) 编曲服务端，基于 Python（`mcp` SDK、`mido`）与 **FluidSynth** 构建，支持多轨表现力 MIDI 编曲及 SoundFont（`.sf2` / `.sf3`）音色合成渲染。

兼容任何支持标准 MCP 协议的宿主或 AI 客户端（如 Antigravity、Claude Desktop、Cursor、Codex 等）。

## 可用 MCP 工具

1. **`list_soundfonts()`**
   扫描 `SOUNDFONTS_DIR` 目录，列出所有可用 `.sf2` / `.sf3` 音色库、文件大小及当前默认启用的音色库。
2. **`list_gm_instruments(query="")`**
   按关键词检索标准 General MIDI Level 1 的 128 种乐器编号（`0–127`）及分类（第 `9` 通道保留为 GM 打击乐鼓组）。
3. **`list_soundfont_presets(soundfont="", query="", bank=None)`**
   解析音色库内部的 `phdr` 预设表，查看扩展 Bank 与鼓组映射（如柔和钢琴、管弦群奏、Bank 128 打击乐套件等）。
4. **`compose_midi(output_path, tempo=72.0, tracks=..., time_signature=[4, 4], tempo_changes=None, ticks_per_beat=480)`**
   生成标准 Type-1 多轨 `.mid` 文件，支持 `bank` 音色库切换（`CC0`）、`program`、音名（如 `"D4"`、`"F#4"`、`"Bb3"`）或 MIDI 音高号（`0–127`）、单轨音量（`CC7`）、声像（`CC10`）、混响/合唱发送量（`CC91`/`CC93`）、延音/表情等自定义控制器 `control_changes`（`CC64`/`CC11`）以及 `tempo_changes` 速度曲线。
5. **`render_midi_to_audio(midi_path, output_path, soundfont="", ...)`**
   通过 FluidSynth 将 MIDI 与指定音色库合成为音频，可选自动裁剪尾部静音、进行 EBU R128 响度标准化（`loudnorm`）、尾部淡出（`afade`），并借助 FFmpeg 导出 `.wav` 或 `.mp3`（未安装 FFmpeg 时可直接导出 `.wav`）。
6. **`compose_and_render(...)`**
   在单次工具调用中连续完成 MIDI 编曲与音频渲染导出，直接返回 `.mid` / `.wav` / `.mp3` 路径与时长信息。

## 环境准备与安装

本仓库**仅分发纯源代码**，不包含 FluidSynth 二进制文件、FFmpeg 或第三方音色库。请从各项目官方渠道获取运行依赖：

1. **安装 `uv`**（`>= 0.4`，需 Python `>= 3.11`）：
   - Windows：`winget install --id=astral-sh.uv -e`
   - macOS / Linux：`curl -LsSf https://astral.sh/uv/install.sh | sh`
2. **安装 FluidSynth**：
   - Windows：从 [FluidSynth Releases](https://github.com/FluidSynth/fluidsynth/releases) 下载官方 `win10-x64` 压缩包，解压至 `bin/fluidsynth/` 目录（或把 `fluidsynth.exe` 加入系统 `PATH`）。
   - macOS：`brew install fluid-synth`
   - Debian / Ubuntu：`sudo apt install fluidsynth`
3. **放置开源 SoundFont 音色库**：
   将 `.sf2` 或 `.sf3` 音色库放入 `soundfonts/` 目录，例如 MIT 协议开源的 MuseScore General 音色库：
   - 轻量 `.sf3` 版（约 38 MB）：`https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/MuseScore_General.sf3`
   - 无损 `.sf2` 版（约 206 MB）：`https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/MuseScore_General.sf2`
4. *（可选）* **安装 FFmpeg** 并确保在 `PATH` 中，用于启用 `.mp3` 导出与响度标准化后期处理。

## 通用 MCP 客户端配置示例

在你的 MCP 客户端配置文件中添加如下服务端配置（将 `/path/to/fluidsynth-mcp` 替换为本地克隆目录）：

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

### 环境变量（可选）

| 变量名 | 用途 | 默认值 |
|---|---|---|
| `FLUIDSYNTH_BIN_DIR` | 查找 `fluidsynth` 可执行文件的目录 | `./bin/fluidsynth` |
| `FLUIDSYNTH_SOUNDFONTS_DIR` | 存放 `.sf2` / `.sf3` 音色库的目录 | `./soundfonts` |
| `FLUIDSYNTH_OUTPUT_DIR` | 输出 `.mid` / `.wav` / `.mp3` 的目录 | `./output` |
| `FLUIDSYNTH_FFMPEG_PATH` | 显式指定 `ffmpeg` 可执行文件路径 | 自动从系统 `PATH` 查找 |

## 运行示例

在 `soundfonts/` 放入音色库并准备好 FluidSynth 后，可运行演示脚本测试整条编曲与渲染链路：

```bash
uv run python compose_demo.py
```

## 开源协议与第三方版权说明

| 组件 | 协议 | 来源 |
|---|---|---|
| `fluidsynth-mcp`（`server.py`、`compose_demo.py`） | **MIT** | 本仓库 |
| `mcp`、`mido`（Python 依赖包） | **MIT** | 由 `uv` 从 PyPI 自动安装 |
| FluidSynth（外部合成器程序） | **LGPL-2.1** | https://github.com/FluidSynth/fluidsynth |
| MuseScore General 音色库 | **MIT** | https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/ |
| FFmpeg（可选外部工具） | **LGPL / GPL** | https://ffmpeg.org/ |

若自行添加其他 `.sf2` / `.sf3` 音色库，请确认对应音色库的授权许可允许您的使用方式。
