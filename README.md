# ⚙️ J.A.R.V.I.S. — Autonomous AI Desktop Assistant & Holographic Cyber Command Deck
### The Complete Voice, Vision, Security, Gesture & System Governance Workstation
**Engineered by — Soumya shrichandani**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-00f3ff.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-PyQt6%20Cyber--Glass-00ff88.svg?style=for-the-badge&logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![Voice](https://img.shields.io/badge/Voice-Microsoft%20Edge--TTS%20Neural-ffb700.svg?style=for-the-badge&logo=microsoft&logoColor=white)](https://github.com/rany2/edge-tts)
[![Tools](https://img.shields.io/badge/Tools-31%20Autonomous%20Actions-0077b6.svg?style=for-the-badge&logo=codewars&logoColor=white)](actions/)
[![Sentinel](https://img.shields.io/badge/Defense-Smart%20Sentinel%20v2.1-ff0044.svg?style=for-the-badge&logo=shield&logoColor=white)](sentinel/)
[![Gestures](https://img.shields.io/badge/Vision-MediaPipe%20Air--Canvas%20v3.4-bd00ff.svg?style=for-the-badge&logo=google&logoColor=white)](gesture_v3/)
[![Mobile](https://img.shields.io/badge/Mobile-FastAPI%20Remote%20Bridge-ff0055.svg?style=for-the-badge&logo=fastapi&logoColor=white)](dashboard/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

---

```text
     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
     ██║███████║██████╔╝██║   ██║██║███████╗
     ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
██╗  ██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║
╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
```

> **"At your service. All 31 autonomous tools, optical gesture tracking, screen vision, and holographic command decks are armed and ready."**  
> *Engineered by **Soumya shrichandani**.*

---

## 🚀 Quick Visual Setup Tutorial

### 1. Open J.A.R.V.I.S.
Launch `python main.py` to open the **Stark Tactical Interface** with the live 60 FPS Arc Reactor HUD, telemetry header, and voice listener:

![Open JARVIS Stark Tactical HUD](assets/hud_preview.jpg)

### 2. Enter Your Name & Gemini API Key
Click **⚙️ SETTINGS** in the top-right navigation bar, enter **Your Name**, paste your **Gemini API Key** (or OpenAI / Groq / local Ollama), and customize your neural voice & theme:

![Enter Gemini API Key and Settings](assets/settings_setup.jpg)

### 3. Click "Create Desktop Shortcut"
Click **📌 Create Desktop Shortcut** at the bottom-left of Settings (and then **💾 Save & Apply Changes**) to pin a custom **Arc Reactor** shortcut (`JARVIS.lnk`) directly to your Windows Desktop for one-click launch!

---

## 📑 Table of Contents

1. [Executive Overview](#-executive-overview)
2. [System Architecture](#-system-architecture)
3. [Holographic Cyber-Glass GUI (PyQt6 @ 60 FPS)](#-holographic-cyber-glass-gui-pyqt6--60-fps)
4. [Floating Desktop AI Companion Orb](#-floating-desktop-ai-companion-orb)
5. [5-Palette Dynamic Cyber Theme Engine](#-5-palette-dynamic-cyber-theme-engine)
6. [Advanced Protection Mode (Smart Sentinel v2.1)](#-advanced-protection-mode-smart-sentinel-v21)
7. [AI Hand Gesture & Air-Canvas Workstation (v3.4)](#-ai-hand-gesture--air-canvas-workstation-v34)
8. [Studio-Grade British Neural Voice & Speech Normalizer](#-studio-grade-british-neural-voice--speech-normalizer)
9. [Dual-Layer Cognitive Engine & Unified LLM Matrix](#-dual-layer-cognitive-engine--unified-llm-matrix)
10. [Complete 31-Tool Autonomous Suite](#-complete-31-tool-autonomous-suite)
11. [Critical Action Safety Gate & Rollback Undo Engine](#-critical-action-safety-gate--rollback-undo-engine)
12. [Wireless Smartphone Remote Command Bridge](#-wireless-smartphone-remote-command-bridge)
13. [Drop-In Plugin Architecture](#-drop-in-plugin-architecture)
14. [Repository Structure](#-repository-structure)
15. [Installation, Configuration & Quickstart](#-installation-configuration--quickstart)
16. [Voice & Terminal Command Cheat Sheet](#-voice--terminal-command-cheat-sheet)
17. [Watermark, Author Attribution & License](#-watermark-author-attribution--license)

---

## 🌟 Executive Overview

**J.A.R.V.I.S.** is a full-spectrum autonomous AI desktop assistant, physical workstation guardian, and cyber-holographic command deck built in Python. It combines a **60 FPS PyQt6 cyber-glassmorphic interface**, **studio-grade British neural voice synthesis**, **MediaPipe optical hand-gesture control & Air-Canvas drawing**, **Smart Sentinel anti-shoulder-surfing physical defense**, and **zero-latency offline OS automation** with a resilient multi-provider cloud/local LLM matrix.

Unlike conventional chatbots that only output text, J.A.R.V.I.S. directly governs your workstation:
- **Zero-Network Local Execution (< 1 ms)**: Power controls, volume, brightness, file search, app launching, window snapping, and mode toggles execute locally in milliseconds without touching the internet.
- **Physical Privacy & Security Defense**: Say *"Jarvis, start advanced protection"* to engage **Smart Sentinel**, which calibrates your face, blurs your entire screen with 100% opaque frosted glass when someone peeks over your shoulder, captures intruder snapshots, supports Thumbs-Up companion authorization, and auto-locks Windows after 20 seconds of absence.
- **Spatial Air-Canvas & Optical Mouse**: Say *"Jarvis, activate hand gesture"* to control your cursor, draw smooth multi-point spline curves in mid-air or directly over desktop apps, and pick colors via a GTA V-style radial wheel.
- **Autonomous Coding, Browser & Deep Research**: Writes/tests code, drives Playwright browsers, crawls multi-source web citations into verified Markdown reports, and monitors live CPU/RAM/Disk/GPU telemetry.
- **Control From Anywhere**: Minimize to a draggable **Floating Desktop Orb** or control your PC from your smartphone over local Wi-Fi via the built-in **FastAPI + WebSocket Mobile Bridge**.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph UI_Layer ["🖥️ Cyber-Glass Holographic UI Layer"]
        HUD["⚡ Core HUD Deck\n(3D Gyroscopic Arc Core & 32-Band Oscilloscope)"]
        Chat["💬 AI Terminal\n(Turn Bubbles & Verified Tool Cards)"]
        Lab["🔬 Research Lab\n(Deep Inquiry & Markdown Report Viewer)"]
        Telem["📊 Telemetry View\n(240° Radial Dials & Per-Core Monitors)"]
        Mem["🧠 Neural Memory\n(Fact Inspector & Knowledge Base)"]
        Settings["⚙️ Settings Console\n(LLM Matrix, Voice & 5 Cyber Themes)"]
        FloatBot["🤖 Floating Desktop Orb\n(Always-on-Top Translucent Companion)"]
        MobileBridge["📱 Wireless Mobile Bridge\n(FastAPI + WebSockets :8080)"]
    end

    subgraph Core_Engine ["⚙️ Central Autonomous Engine (core/engine.py)"]
        LocalCmd["⚡ Local Zero-Network Commander (< 1 ms)"]
        Registry["📦 Action Registry (31 Tools + Plugins)"]
        SafetyGate["🛡️ Critical Safety Gate & Undo Stack"]
        AudioMgr["🎙️ Acoustic Manager & Wake-Word Listener"]
        VoiceEngine["🔊 Microsoft Edge-TTS + Speech Normalizer"]
    end

    subgraph Subsystems ["🤖 Autonomous Subsystems & Vision Pipelines"]
        Sentinel["🛡️ Smart Sentinel v2.1\n(Anti-Shoulder-Surfer, Frosted Blur & Auto-Lock)"]
        GestureSys["🖐️ Hand Gesture Workstation v3.4\n(21-Landmark Air-Mouse & Spline Air-Canvas)"]
        LLMMatrix["🧠 Unified LLM Matrix\n(Gemini Ladder, GPT-4o, Claude, Groq, Ollama)"]
    end

    HUD <--> Core_Engine
    Chat <--> Core_Engine
    Lab <--> Core_Engine
    Telem <--> Core_Engine
    Mem <--> Core_Engine
    Settings <--> Core_Engine
    FloatBot <--> Core_Engine
    MobileBridge <--> Core_Engine

    Core_Engine --> LocalCmd
    Core_Engine --> Registry
    Core_Engine --> SafetyGate
    Core_Engine --> VoiceEngine
    Registry --> Sentinel
    Registry --> GestureSys
    Core_Engine --> LLMMatrix
```

---

## 🖥️ Holographic Cyber-Glass GUI (PyQt6 @ 60 FPS)

J.A.R.V.I.S. runs a custom frameless **Cyber-Glassmorphism** desktop shell (`gui/app_window.py`) engineered purely with PyQt6 vector painting—delivering **60 FPS** fluid animations with zero heavy OpenGL overhead.

### 1. ⚡ CORE HUD Deck (`gui/hud_deck.py` & `gui/core_visualizer.py`)
The primary command cockpit visualizing live assistant cognition:
- **3D Gyroscopic Cyber Core (`CyberCore3D`)**:
  - Multi-axis rotating perspective rings spinning at distinct angular velocities (`_phase_inner`, `_phase_mid`, `_phase_outer`).
  - Dynamic acoustic plasma core that expands and pulses in real time in sync with microphone input and TTS speech visemes.
  - 40-particle orbital physics simulation with smooth sinusoidal luminescence decay.
- **Dynamic Speech & Status Ticker**:
  - Live subtitle bar displaying wake-word detections, active status (`STANDBY`, `LISTENING`, `SPEAKING`, `THINKING`, `MUTED`), and spoken responses.
- **Dual-Channel Neon Oscilloscope & 32-Bar Equalizer (`AudioVisualizer`)**:
  - Real-time 32-band frequency spectrum analyzer + sine-wave oscilloscope running at 40 FPS with ambient idle resonance.
- **9-Button Tactical Quick Action Dock**:
  - 🎤 **Listen Now** — Immediately triggers vocal command capture.
  - 🔇 **Toggle Mute** — Deafens/unmutes microphone hardware.
  - 🖐️ **Hand Gesture** — Launches the MediaPipe Hand Gesture & Air-Canvas Workstation.
  - 🛡️ **Protection** — Launches **Smart Sentinel Advanced Protection Mode**.
  - 👁️ **Scan Screen** — Captures and analyzes the active desktop screen.
  - 📷 **Optical Cam** — Takes a webcam snapshot for visual inspection.
  - 📰 **Briefing** — Generates the executive morning briefing.
  - ⚡ **Diagnostics** — Runs a live hardware & dependency diagnostic audit.
  - ↩️ **Undo** — Reverts the last reversible action on the rollback stack.

### 2. 💬 AI Terminal & Verified Tool Cards (`gui/chat_terminal.py`)
A high-contrast developer console for text commands and audit trails:
- **Sender-Differentiated Message Bubbles**: Distinct neon styling for **SIR** (User) and **J.A.R.V.I.S.** (Assistant) with timestamps.
- **Verified Tool Execution Cards**: Every tool invocation renders a structured glass card showing:
  - Tool name & status badge (`done` in emerald, `unverified` in amber, `failed` in crimson).
  - Exact JSON/dictionary arguments passed to the handler.
  - Execution result message and timestamp.
- **Command Input & Buffer Controls**: Press `Enter` to execute any command or `🗑️ Clear` to flush the terminal.

### 3. 🔬 Autonomous Research Laboratory (`gui/research_lab.py`)
An end-to-end automated intelligence workstation:
- **Mission Control Bar**: Enter any open-ended topic (e.g., *"Advances in solid-state batteries 2026"*).
- **Multi-Stage Research Pipeline**: Formulates targeted sub-questions ➔ crawls web sources via DuckDuckGo & HTML parsers ➔ extracts and verifies verbatim quotes ➔ synthesizes cited Markdown reports into `reports/`.
- **Live Progress Bar & Markdown Viewer**: Streams stage progress and renders the resulting cited report directly inside the deck with clickable external citations.

### 4. 📊 Hardware Telemetry Matrix (`gui/telemetry_view.py`)
A real-time system health cockpit refreshing every **1.5 seconds**:
- **4 Circular Radial Gauges (240° Neon Sweep)**:
  - **CPU Utilization (%)**
  - **RAM Memory Usage (%)**
  - **Disk C: Capacity (%)**
  - **Dedicated GPU Load (%)** (with GPU model detection via `pynvml`)
- **Per-Core Logical Thread Monitors**: Individual live progress bars for every CPU thread/core, plus battery and storage diagnostics.

### 5. 🧠 Neural Memory Matrix Inspector (`gui/memory_view.py`)
Persistent long-term memory management backed by `config/memory_matrix.json`:
- **Teach JARVIS Input**: Store personal preferences, hardware setups, coding styles, or facts in 1 click.
- **Instant Keyword Search**: Live filter across all stored memory entries.
- **Structured Audit Table**: View Fact ID, Category, Fact Description, and 1-click **Forget/Delete** controls.

### 6. ⚙️ Settings & Provider Matrix Console (`gui/settings_dialog.py`)
Live configuration modal without editing JSON files manually:
- **LLM Provider Switcher**: Choose between `gemini`, `openai`, `groq`, `deepseek`, `ollama`, and `lm_studio`.
- **Masked API Key Vault**: Password-masked input fields for Gemini and OpenAI/Groq keys.
- **Voice & Audio Controls**: Switch between `edgetts` (Neural) and `pyttsx3` (Offline SAPI), adjust speech rate/volume, and select audio devices.
- **Live Theme Switcher**: Preview and apply any of the 5 cyber themes immediately across all windows.

---

## 🤖 Floating Desktop AI Companion Orb

When you minimize the main J.A.R.V.I.S. window (or click **🤖 Desktop Bot** in the custom titlebar), the **Floating Desktop Companion Orb** (`gui/floating_bot.py`) stays active on your screen:
- **Always-on-Top Translucent Widget (`140×160 px`)**: Anchors cleanly at the bottom-right corner without obstructing your workflow.
- **Live Viseme & State Pulsation**: Glows and pulses with microphone/TTS amplitude and reflects `ONLINE`, `LISTENING`, `SPEAKING`, or `THINKING`.
- **Draggable Anywhere**: Left-click and drag to position anywhere on any monitor.
- **Double-Click to Restore**: Double-click the orb to bring back the full Command Center.
- **Right-Click Tactical Context Menu**:
  - 🖥️ *Open Command Center*
  - 💬 *Quick Command Bar* (toggles an inline text input right under the orb)
  - 🖐️ *Hand Gesture Workstation*
  - 🛡️ *Advanced Protection (Sentinel)*
  - 📌 *Create Desktop Shortcut*
  - 📰 *Executive Briefing*
  - ⚡ *Diagnostics*
  - 📸 *Capture Screenshot*
  - ✕ *Hide to Tray*

---

## 🎨 5-Palette Dynamic Cyber Theme Engine

Defined in `gui/theme_engine.py`, every palette dynamically regenerates the global Qt stylesheet (glass backgrounds, neon borders, hover glows, scrollbars, and 3D Core colors) in real time:

| Theme Name | Theme ID | Primary Accent | Aesthetic Profile |
|---|---|---|---|
| 💠 **Cyber Arc Cyan** | `arc_cyan` | `#00f3ff` | Classic Arc Reactor cyan, deep navy glass, luminous blue-cyan glow *(Default)* |
| 🏆 **Apex Titanium Gold** | `cyber_gold` | `#ffb700` | Autonomous AI titanium gold, warm obsidian amber glass, high-contrast HUD |
| 🩸 **Neon Crimson** | `neon_crimson` | `#ff0044` | Tactical alert crimson, dark obsidian glass, high-urgency neon highlights |
| 🔮 **Quantum Realm Violet** | `deep_violet` | `#bd00ff` | Quantum ultraviolet cards, deep purple glass, futuristic neon violet trim |
| 🌿 **Cyber Matrix Emerald** | `matrix_emerald` | `#00ff66` | Terminal phosphor green, dark emerald glass, classic cyberpunk matrix look |

---

## 🛡️ Advanced Protection Mode (Smart Sentinel v2.1)

Say **"Jarvis, start advanced protection"** (or click `🛡️ Protection` in the HUD / Floating Orb menu) to activate the **Smart Sentinel** (`sentinel/`) physical workstation defense daemon:

### Core Defense Capabilities
1. **3-Second Operator Face Calibration**:
   - Scans and locks the primary authorized operator's facial profile (`0% -> 100%`) at startup.
2. **Anti-Shoulder-Surfing Multi-Face Detection**:
   - Continuously monitors 100% of the webcam frame (`0.00` to `1.00`) using **Dual-Cascade Fusion** (frontal + left/right profile detection) and **CLAHE Adaptive Lighting Equalization** for dark rooms or bright backlighting.
   - Built-in **18-frame (~0.6s) inertial tracking memory** prevents false alarms when you tilt your head, blink, or speak.
3. **100% Opaque Gaussian Frosted Privacy Blur (`sentinel/privacy_shield.py`)**:
   - The instant a second face (lurker/shoulder-surfer) is confirmed over 4 consecutive frames, Sentinel captures the screen and spawns a **100% opaque (`-alpha 1.0`) frosted glass blur** over your entire display—completely hiding code, chats, and confidential documents.
   - Automatically restores your desktop once the lurker leaves (8 consecutive single-face frames).
4. **👍 Thumbs-Up Companion Authorization (`sentinel/gesture.py`)**:
   - Working with a trusted friend or colleague? Show a **Thumbs-Up** gesture to the webcam (powered by MediaPipe `hand_landmarker.task`) or press `[T]` to authorize them and dismiss the blur immediately. Press `[R]` to reset trust.
5. **⏱️ 20-Second Walk-Away Auto-Lock**:
   - If you step away from your desk, Sentinel plays a warning audio beep at **15 seconds** and automatically locks Windows (`Win + L`) at **20 seconds**. Returning anytime before 20s cancels the timer instantly.
6. **📸 Automatic Intruder Evidence Capture**:
   - Silently saves timestamped JPEG snapshots of anyone peeking over your shoulder into `intruders/` (with a 5-second cooldown).
7. **🔊 Synthesized Cyber Audio Alerts (`sentinel/audio_alert.py`)**:
   - Non-blocking tactical warning tones on threat detection and ascending chimes on authorization/recovery.
8. **🕵️ Cinematic Tactical HUD & Stealth Mode**:
   - Live OpenCV radar HUD (`sentinel/telemetry.py`) with targeting brackets and DEFCON threat status—press `[S]` anytime to toggle **Stealth Mode** (100% invisible background monitoring).

### Smart Sentinel Tactical Hotkeys
| Key / Gesture | Action | Description |
|---|---|---|
| 👍 **Thumbs-Up** | **Trust Companion** | Authorizes the person behind you and unblurs the screen |
| `[ C ]` | **Test Privacy Blur** | Manually toggles the frosted privacy shield |
| `[ T ]` | **Trust (Keyboard)** | Keyboard fallback to authorize companion |
| `[ R ]` | **Reset Trust** | Revokes companion trust and restores strict defense |
| `[ L ]` | **Instant Lock** | Immediately locks Windows (`Win + L`) |
| `[ S ]` | **Stealth Mode** | Hides/shows the Sentinel camera HUD window |
| `[ Q ]` / `[ Esc ]` | **Quit Sentinel** | Shuts down Advanced Protection cleanly |

---

## 🖐️ AI Hand Gesture & Air-Canvas Workstation (v3.4)

Say **"Jarvis, activate hand gesture"** (or click `🖐️ Hand Gesture`) to launch the **MediaPipe + OpenCV Hand Tracking & Air-Canvas Workstation** (`gesture_v3/` & `gesture_runner.py`):

```text
Camera Stream (1280×720 MJPG) ➔ MediaPipe 21 Landmarks ➔ Adaptive Smoother ➔ Intent Classifier ➔ Physics / Spline ➔ Air-Canvas / Desktop Overlay
```

- **Optical Air-Mouse Control**: Navigate your cursor, click, scroll, and interact touchlessly using natural hand landmarks with adaptive jitter smoothing (`perception/adaptive_smoother.py`).
- **Custom Sleep / Wake Gesture**: Hold a **Thumbs-Up for 0.8 seconds** to freeze all optical mouse/drawing input while keeping the pipeline alive; hold Thumbs-Up again to wake.
- **Multi-Point Spline Air-Canvas (`drawing/air_canvas.py`)**: Draw smooth, continuous B-spline curves in mid-air with zero segment stutter, plus automatic shape recognition (`drawing/shape_recognizer.py`).
- **Transparent Desktop Overlay (`drawing/desktop_overlay.py`)**: Annotate and draw directly over running applications, slides, or games.
- **GTA V Radial Color Wheel Latching**: Pinch thumb & middle finger to summon a radial wheel and aim with your index finger to pick colors, or press keys **`1`–`5`** to switch colors instantly.
- **Fist-Clear Gesture**: Hold a closed fist for 8 frames to wipe the canvas clean.

---

## 🔊 Studio-Grade British Neural Voice & Speech Normalizer

Powered by `core/voice_engine.py`, `core/audio_manager.py`, and `core/viseme.py`:
- **Microsoft Edge-TTS (`en-GB-RyanNeural`)**: Delivers a calm, articulate, British assistant voice.
- **Intelligent Speech Text Normalizer**:
  - Converts technical identifiers into natural speech (`set_volume` ➔ *"set volume"*, `100%` ➔ *"one hundred percent"*).
  - Strips Markdown code blocks, raw URLs, and internal `<think>` reasoning tags before synthesis so J.A.R.V.I.S. never reads symbols aloud.
- **Real-Time PCM Viseme Streaming**: Decodes neural audio into float32 PCM samples on the fly to drive the 60 FPS 3D Arc Reactor and 32-band Oscilloscope.
- **Automatic Offline SAPI Fallback (`pyttsx3`)**: Seamlessly switches to local Windows speech synthesis whenever internet access is unavailable.
- **Wake-Word & Push-to-Talk**: Supports continuous `"Hey Jarvis"` wake-word listening (`core/wake_word.py`) or configurable hotkeys (`ctrl+space` via `core/hotkey.py`).

---

## 🧠 Dual-Layer Cognitive Engine & Unified LLM Matrix

J.A.R.V.I.S. routes every command through a **2-tier intelligence pipeline** (`core/engine.py`):

1. **Tier 1 — Instant Local Commander (`core/local_commander.py`)**:
   - Pattern-matches OS, file, app, volume, brightness, power, memory, hand gesture, and advanced protection commands **100% offline in < 1 ms**.
2. **Tier 2 — Unified Cognitive LLM Matrix (`core/llm_matrix.py`)**:
   - Handles open-ended reasoning, multi-step autonomous coding, deep research, and complex tool chaining.
   - **Automatic Failover Model Ladder**: `gemini-3.5-flash-lite` ➔ `gemini-flash-lite-latest` ➔ `gemini-3.8-flash` ➔ `gemini-3.5-flash` ➔ `gemini-flash-latest` ➔ `gemini-2.0-flash`.
   - **Multi-Provider Support**: Google Gemini, OpenAI (`GPT-4o`), Anthropic (`Claude 3.5`), DeepSeek (`R1/V3`), Groq (`Llama-3.3-70b`), plus 100% offline local models via **Ollama** (`localhost:11434`) and **LM Studio** (`localhost:1234`).

---

## ⚡ Complete 31-Tool Autonomous Suite

All tools are auto-discovered at startup by `core/action_registry.py` from `actions/` and `plugins/`:

| # | Tool Name | Core Capabilities | Latency | Network |
|---:|---|---|---|---|
| 1 | `computer_control` | Shutdown, restart, sleep, lock, cancel shutdown, volume %, mute, brightness, screenshot, recycle bin | `< 1 ms` | **Offline** |
| 2 | `computer_settings` | Volume, mute, brightness, media playback, Wi-Fi scanning, Bluetooth, power plans, display, battery | `< 5 ms` | **Offline** |
| 3 | `open_app` | Smart application launcher with process tracking & 'Raise don't duplicate' window focusing | `< 10 ms` | **Offline** |
| 4 | `app_launcher` | Opens, focuses, lists running processes, and gracefully terminates desktop applications | `< 10 ms` | **Offline** |
| 5 | `file_commander` | High-speed multi-drive file search, instant launch (`open file`), reveal in Explorer, doc preview | `< 30 ms` | **Offline** |
| 6 | `file_controller` | List directories, create files/folders, move, copy, rename, and safe delete | `< 5 ms` | **Offline** |
| 7 | `file_processor` | Extracts & inspects text/tables from PDF (`pdfplumber`/`PyPDF2`), DOCX, PPTX, XLSX, and code | `< 50 ms` | **Offline** |
| 8 | `desktop_control` | Wallpaper switching, desktop icon tidying, window snapping (left, right, max, min), virtual desktops | `< 5 ms` | **Offline** |
| 9 | `system_telemetry` | Radial metrics & per-core thread loads for CPU, RAM, Disk C:, and Dedicated GPU (`pynvml`) | `< 2 ms` | **Offline** |
| 10 | `reminder` | OS-native scheduled reminders via Windows Task Scheduler + audible vocal alerts when due | `< 10 ms` | **Offline** |
| 11 | `routines` | Daily executive morning briefings, periodic health audits, and quiet-hours enforcement | `Hybrid` | **Hybrid** |
| 12 | `screen_vision` | Optical screen capture, active window inspection, and webcam snapshot capture | `< 80 ms` | **Offline** |
| 13 | `hand_gesture` | Activates/deactivates MediaPipe AI Hand Gesture & Air-Canvas Workstation (`gesture_v3`) | `< 200 ms` | **Offline** |
| 14 | `advanced_protection` | Activates/deactivates **Smart Sentinel v2.1** (anti-shoulder-surfing blur, snapshots, 20s auto-lock) | `< 200 ms` | **Offline** |
| 15 | `memory_manager` | Stores, recalls, searches, and audits persistent user facts & preferences (`memory_matrix.json`) | `< 1 ms` | **Offline** |
| 16 | `dev_agent` | Autonomous software engineer: reads, edits, tests, and repairs source code across repositories | `Cognitive` | **Cloud/Local** |
| 17 | `code_helper` | Writes, explains, syntax-checks, and executes Python code snippets safely | `< 50 ms` | **Offline** |
| 18 | `browser_control` | Full Playwright browser automation: navigate, click, fill forms, extract tables, manage tabs | `Web` | **Online** |
| 19 | `deep_research` | Autonomous multi-source research, verbatim quote verification, and cited Markdown reports | `Web` | **Online** |
| 20 | `web_intel` | Multi-mode DuckDuckGo intelligence search (news, research, prices, comparisons) | `Web` | **Online** |
| 21 | `web_search` | Rapid real-time web search for current facts and live queries | `Web` | **Online** |
| 22 | `youtube_video` | YouTube search, `yt-dlp` direct stream extraction, playback, and transcript summarization | `Web` | **Online** |
| 23 | `video_player` | Displays local video files, images, or YouTube streams directly | `Hybrid` | **Hybrid** |
| 24 | `media_player` | Plays music streams, YouTube audio, or local media files | `Hybrid` | **Hybrid** |
| 25 | `weather_report` | Live meteorological conditions and multi-day forecasts for any city | `Web` | **Online** |
| 26 | `flight_finder` | Real-time Google Flights search and price comparisons | `Web` | **Online** |
| 27 | `game_updater` | Scans local Steam / Epic Games libraries, detects updates, and summarizes patch notes | `Hybrid` | **Hybrid** |
| 28 | `send_message` | Formats and sends messages via WhatsApp, Telegram, or email clients | `Web` | **Online** |
| 29 | `messaging` | Prepares pre-populated chats and dispatches communications | `Hybrid` | **Hybrid** |
| 30 | `background_tasks` | Checkpointed background worker for long-running autonomous missions | `< 5 ms` | **Offline** |
| 31 | `system_protocol` | Drop-in plugin presets (`focus_mode`, `clean_slate`, `stealth`, `overclock`) | `< 5 ms` | **Offline** |

---

## 🛡️ Critical Action Safety Gate & Rollback Undo Engine

- **Human-in-the-Loop Authorization (`core/safety_gate.py`, `core/confirm.py`)**:
  - Irreversible or high-impact actions (shutdown, restart, drive formatting, permanent wipes) pause and present a confirmation modal in the PyQt6 GUI before execution.
- **Recoverable Deletions (`Send2Trash`)**:
  - File deletions move items to the OS Recycle Bin rather than permanently unlinking them.
- **In-Memory Undo Stack (`core/undo_system.py`, `core/undo.py`)**:
  - Say *"Jarvis, undo"* or click `↩️ Undo` in the HUD dock to reverse recent operations.

---

## 📱 Wireless Smartphone Remote Command Bridge

Built into `dashboard/server.py` and `dashboard/static/` (`index.html`, `app.js`, `styles.css`):
- **FastAPI + WebSockets Server**: Automatically starts on port `8080` when J.A.R.V.I.S. launches.
- **Zero Mobile App Required**: Open `http://<YOUR-PC-IP>:8080` on any iOS or Android browser over local Wi-Fi.
- **Mobile Cyber HUD Features**:
  - Live CPU, RAM, Disk, and GPU telemetry cards.
  - Animated Arc Core status & live subtitle feed.
  - Instant tactical buttons (`Briefing`, `Diagnostics`, `Screen Scan`, `Toggle Mute`) + terminal command input.

---

## 🧩 Drop-In Plugin Architecture

Extend J.A.R.V.I.S. by dropping any `.py` file into `plugins/` exporting a `TOOL_DEFINITION` dictionary (see [plugins/example_plugin.py](plugins/example_plugin.py)):

```python
TOOL_DEFINITION = {
    "name": "my_custom_tool",
    "description": "What this tool does and when JARVIS should invoke it.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "arg": {"type": "STRING", "description": "Input parameter"}
        },
        "required": ["arg"]
    },
    "handler": my_handler_function
}
```
`ActionRegistry.discover_all()` automatically loads it and exports schemas to both Gemini and OpenAI tool formats.

---

## 📁 Repository Structure

```text
JARVIS/
├── main.py                     # Primary PyQt6 GUI + Engine + Mobile Bridge entrypoint
├── readme.py                   # Interactive CLI diagnostics, TTS tester & launcher
├── create_shortcut.py          # Windows Desktop .lnk shortcut creator (pythonw.exe)
├── gesture_runner.py           # Standalone MediaPipe Hand Gesture & Air-Canvas runner
├── sentinel_runner.py          # Standalone Smart Sentinel Advanced Protection runner
├── run.bat / run.ps1           # 1-Click Windows Batch & PowerShell launchers
├── requirements.txt            # Python dependencies
├── pyproject.toml / setup.py   # Package metadata & console entrypoints
├── hand_landmarker.task        # MediaPipe 21-point hand landmarker model
│
├── actions/                    # 30 built-in autonomous action modules (incl. advanced_protection.py)
├── core/                       # Engine, LLM Matrix, Local Commander, Voice, STT, Safety Gate, Undo, Memory
├── gui/                        # PyQt6 Cyber-Glass HUD, 3D Core, Oscilloscope, Terminal, Lab, Telemetry, Bot, Themes
├── sentinel/                   # Smart Sentinel v2.1 (Detector, Frosted Privacy Shield, Audio Alert, Gesture Trust, HUD)
├── gesture_v3/                 # MediaPipe Hand Tracking, Adaptive Smoother, Intent Classifier, Air-Canvas & Overlay
├── dashboard/                  # FastAPI + WebSocket Wireless Mobile Bridge & static web HUD
├── plugins/                    # Drop-in custom tool plugins (example_plugin.py)
├── config/                     # config.json.example, memory_matrix.json & config loader
├── reports/                    # Generated Deep Research Markdown intelligence reports
├── drawings/                   # Saved Air-Canvas artwork
└── intruders/                  # Timestamped Smart Sentinel intruder snapshots (git-ignored)
```

---

## 🚀 Installation, Configuration & Quickstart

### 1. Prerequisites
- **OS**: Windows 10 / 11 (recommended for full Win32 power/audio/lock controls), macOS, or Linux.
- **Python**: `3.10`, `3.11`, `3.12`, or `3.13`.
- **Hardware**: Microphone, speakers, and webcam (for Hand Gesture, Optical Cam, and Smart Sentinel).

### 2. Install Dependencies
```bash
cd c:\gg\JARVIS
pip install -r requirements.txt
```

### 3. Configure API Keys (Optional for Cloud LLMs)
Copy `config/config.json.example` to `config/config.json` (or configure directly inside the GUI **⚙️ SETTINGS** modal) and add your Gemini / OpenAI / Groq / DeepSeek API key—or point to a local **Ollama** / **LM Studio** server.

### 4. Launch J.A.R.V.I.S.
- **Desktop Shortcut (Recommended — Zero Console Popup)**:
  ```bash
  python create_shortcut.py
  ```
- **1-Click Launchers**: Double-click `run.bat` or run `./run.ps1` in PowerShell.
- **Interactive CLI Companion & Diagnostics**:
  ```bash
  python readme.py
  ```
- **Direct Launch**:
  ```bash
  python main.py
  ```

---

## 🗣️ Voice & Terminal Command Cheat Sheet

| Category | Example Commands |
|---|---|
| **Advanced Protection** | *"Jarvis, start advanced protection"*, *"stop advanced protection"*, *"advanced protection status"* |
| **Hand Gesture & Air-Canvas** | *"Jarvis, activate hand gesture"*, *"stop hand gesture"*, *"hand gesture status"* |
| **System & Power** | *"Set volume to 40%"*, *"mute audio"*, *"brightness 70%"*, *"take a screenshot"*, *"lock workstation"* |
| **Files & Apps** | *"Open Chrome"*, *"close Notepad"*, *"find resume.pdf"*, *"open downloads"* |
| **Memory** | *"Remember my preferred editor is VS Code"*, *"what do you remember about me?"* |
| **Research & Web** | *"Deep research on fusion energy 2026"*, *"weather in Mumbai"*, *"search latest AI news"* |
| **Undo & Diagnostics** | *"Jarvis, undo"*, *"run diagnostics"*, *"morning briefing"* |

---

## 📜 Watermark, Author Attribution & License

Engineered by **Soumya shrichandani**. Every module across the codebase bears verified author attribution:

```python
# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
```

Licensed under the **MIT License** — see [LICENSE](LICENSE) for details.  
Copyright (c) 2026 **Soumya shrichandani**. All rights reserved.
