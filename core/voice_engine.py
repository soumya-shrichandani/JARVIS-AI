"""
JARVIS - Neural Voice Synthesis Engine
High-fidelity Microsoft Edge-TTS neural speech with Ryan/Christopher voices, natural prosody,
speech normalization (no robotic character spelling), and real-time audio amplitude streaming.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import asyncio
import os
import queue
import re
import tempfile
import threading
import time
from pathlib import Path
from typing import Callable, List, Optional

import numpy as np

try:
    import edge_tts
    HAVE_EDGE_TTS = True
except ImportError:
    HAVE_EDGE_TTS = False

try:
    import miniaudio
    HAVE_MINIAUDIO = True
except ImportError:
    HAVE_MINIAUDIO = False

try:
    import sounddevice as sd
    HAVE_SOUNDDEVICE = True
except ImportError:
    HAVE_SOUNDDEVICE = False

try:
    import pyttsx3
    HAVE_PYTTSX3 = True
except ImportError:
    HAVE_PYTTSX3 = False


def normalize_text_for_speech(text: str) -> str:
    """
    Cleans and expands text so the neural voice speaks like a natural, fluent human.
    Eliminates letter-by-letter spelling of acronyms, technical symbols, underscores, and URLs.
    """
    if not text:
        return ""

    # 1. Remove internal reasoning / thinking tags
    clean = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)

    # 2. Remove markdown code blocks completely
    clean = re.sub(r"```.*?```", " I have displayed the code on your screen, Sir. ", clean, flags=re.DOTALL)
    clean = re.sub(r"`([^`]+)`", r"\1", clean)

    # 3. Replace markdown formatting characters
    clean = re.sub(r"[*#_~>\[\]]", " ", clean)

    # 4. Fix specific acronyms that robotic engines spell out
    clean = re.sub(r"\bJ\.A\.R\.V\.I\.S\.\b", "Jarvis", clean, flags=re.IGNORECASE)
    clean = re.sub(r"\bJ\.A\.R\.V\.I\.S\b", "Jarvis", clean, flags=re.IGNORECASE)
    clean = re.sub(r"\bJARVIS\b", "Jarvis", clean)
    clean = re.sub(r"\bUI\b", "interface", clean)
    clean = re.sub(r"\bHUD\b", "heads up display", clean)
    clean = re.sub(r"\bRAM\b", "memory", clean)
    clean = re.sub(r"\bGB\b", "gigabytes", clean)
    clean = re.sub(r"\bMB\b", "megabytes", clean)
    clean = re.sub(r"\bKB\b", "kilobytes", clean)
    clean = re.sub(r"\bFPS\b", "frames per second", clean)
    clean = re.sub(r"\bURL\b", "web link", clean)
    clean = re.sub(r"\bAPI\b", "A P I", clean)
    clean = re.sub(r"\bMark\s+[IVXLCDM]+\b", "", clean, flags=re.IGNORECASE)
    clean = re.sub(r"\bMark\s+\d+\b", "", clean, flags=re.IGNORECASE)

    # 5. Fix technical symbols and paths
    clean = re.sub(r"http[s]?://\S+", "web link", clean)
    clean = re.sub(r"[A-Za-z]:\\[\w\\.\-]+", "the specified file path", clean)
    clean = re.sub(r"_", " ", clean)  # Replace underscores so 'set_volume' is 'set volume'
    clean = re.sub(r"%", " percent", clean)
    clean = re.sub(r"&", " and ", clean)
    clean = re.sub(r"@", " at ", clean)
    clean = re.sub(r"\+", " plus ", clean)
    clean = re.sub(r"/", ", ", clean)
    clean = re.sub(r"\\", " ", clean)
    clean = re.sub(r"[<>{}\|=]", " ", clean)
    clean = re.sub(r"\s*;\s*", ", ", clean)
    clean = re.sub(r"\s*:\s*", ", ", clean)

    # 6. Smooth out excess spaces and trailing punctuation
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


class VoiceEngine:
    """High-fidelity voice engine delivering studio-grade speech output."""

    # Curated premium voices (Natural, fluent, commanding, non-robotic)
    DEFAULT_VOICE = "en-US-ChristopherNeural"  # Deep, thick, authoritative, fluent male voice
    DEFAULT_RATE = "-4%"
    DEFAULT_PITCH = "-14Hz"
    ALT_VOICES = {
        "christopher": "en-US-ChristopherNeural",
        "strong": "en-US-ChristopherNeural",
        "authority": "en-US-ChristopherNeural",
        "andrew": "en-US-AndrewNeural",
        "brian": "en-US-BrianNeural",
        "ryan": "en-GB-RyanNeural",
        "thomas": "en-GB-ThomasNeural",
        "british": "en-GB-RyanNeural",
        "british_male": "en-GB-RyanNeural",
        "british_female": "en-GB-SoniaNeural",
        "sonia": "en-GB-SoniaNeural",
        "american": "en-US-ChristopherNeural",
        "american_male": "en-US-ChristopherNeural",
        "guy": "en-US-GuyNeural",
        "steffan": "en-US-SteffanNeural",
        "american_calm": "en-US-GuyNeural",
        "aria": "en-US-AriaNeural",
        "female": "en-US-AriaNeural",
        "jenny": "en-US-JennyNeural",
        "neerja": "en-IN-NeerjaNeural",
        "indian": "en-IN-NeerjaNeural",
        "indian_female": "en-IN-NeerjaNeural",
        "prabhat": "en-IN-PrabhatNeural",
        "indian_male": "en-IN-PrabhatNeural",
        "william": "en-AU-WilliamNeural",
        "australian": "en-AU-WilliamNeural",
        "connor": "en-IE-ConnorNeural",
        "irish": "en-IE-ConnorNeural"
    }

    @classmethod
    def get_available_voices(cls) -> List[tuple[str, str]]:
        return [
            ("Christopher (Strong Authoritative Male)", "en-US-ChristopherNeural"),
            ("Andrew (Warm Confident Fluent Male)", "en-US-AndrewNeural"),
            ("Brian (Natural Sincere Male)", "en-US-BrianNeural"),
            ("Ryan (British Male)", "en-GB-RyanNeural"),
            ("Thomas (British Calm Male)", "en-GB-ThomasNeural"),
            ("Steffan (Rational Deep Male)", "en-US-SteffanNeural"),
            ("Guy (American Casual Male)", "en-US-GuyNeural"),
            ("Sonia (British Female)", "en-GB-SoniaNeural"),
            ("Aria (American Female)", "en-US-AriaNeural"),
            ("Jenny (American Friendly Female)", "en-US-JennyNeural"),
            ("Neerja (Indian English Female)", "en-IN-NeerjaNeural"),
            ("Prabhat (Indian English Male)", "en-IN-PrabhatNeural"),
            ("William (Australian Male)", "en-AU-WilliamNeural"),
            ("Connor (Irish Male)", "en-IE-ConnorNeural")
        ]

    def __init__(self, voice_name: str = DEFAULT_VOICE):
        self._voice_name = voice_name
        self._rate = self.DEFAULT_RATE
        self._pitch = self.DEFAULT_PITCH
        self._provider = "edgetts" if HAVE_EDGE_TTS else "pyttsx3"
        try:
            from config import load_config
            v_cfg = load_config().get("voice", {})
            cfg_voice = v_cfg.get("edge_voice")
            if cfg_voice:
                self._voice_name = self.ALT_VOICES.get(cfg_voice, cfg_voice)
            cfg_provider = v_cfg.get("tts_provider")
            if cfg_provider:
                self._provider = cfg_provider.lower()
            if v_cfg.get("edge_rate"):
                self._rate = str(v_cfg["edge_rate"])
            if v_cfg.get("edge_pitch"):
                self._pitch = str(v_cfg["edge_pitch"])
        except Exception:
            pass

        self._speech_queue: queue.Queue = queue.Queue()
        self._is_speaking = False
        self._stop_requested = False
        self._speaking_callbacks: List[Callable[[bool], None]] = []
        self._viseme_callbacks: List[Callable[[float], None]] = []
        self._lock = threading.Lock()
        self._worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self._worker_thread.start()

    def set_voice(self, voice_name: str) -> None:
        """Sets Edge-TTS voice identifier."""
        self._voice_name = self.ALT_VOICES.get(voice_name, voice_name)

    def set_provider(self, provider: str) -> None:
        self._provider = provider.lower()

    def add_speaking_callback(self, cb: Callable[[bool], None]) -> None:
        self._speaking_callbacks.append(cb)

    def add_viseme_callback(self, cb: Callable[[float], None]) -> None:
        self._viseme_callbacks.append(cb)

    def _notify_speaking(self, active: bool) -> None:
        self._is_speaking = active
        for cb in self._speaking_callbacks:
            try:
                cb(active)
            except Exception:
                pass

    def _notify_viseme(self, level: float) -> None:
        for cb in self._viseme_callbacks:
            try:
                cb(level)
            except Exception:
                pass

    def stop(self) -> None:
        """Stops current audio playback and clears queue."""
        self._stop_requested = True
        try:
            if HAVE_SOUNDDEVICE:
                sd.stop()
        except Exception:
            pass
        with self._speech_queue.mutex:
            self._speech_queue.queue.clear()
        self._notify_speaking(False)
        self._notify_viseme(0.0)

    def speak(self, text: str, priority: bool = False) -> None:
        """Enqueues an utterance for speech synthesis."""
        clean = normalize_text_for_speech(text)
        if not clean:
            return
        if priority:
            self.stop()
        self._speech_queue.put(clean)

    def _speech_worker(self) -> None:
        """Continuous consumer thread delivering speech with real-time waveform audio streaming."""
        while True:
            text = self._speech_queue.get()
            self._stop_requested = False
            self._notify_speaking(True)

            try:
                if self._provider == "edgetts" and HAVE_EDGE_TTS and HAVE_MINIAUDIO and HAVE_SOUNDDEVICE:
                    success = self._speak_edge_stream(text)
                    if not success:
                        self._speak_pyttsx3(text)
                else:
                    self._speak_pyttsx3(text)
            except Exception as exc:
                print(f"[VoiceEngine] Synthesis error: {exc}")
                try:
                    self._speak_pyttsx3(text)
                except Exception:
                    pass
            finally:
                self._notify_speaking(False)
                self._notify_viseme(0.0)
                self._speech_queue.task_done()

    def _speak_edge_stream(self, text: str) -> bool:
        """Synthesizes Edge-TTS audio stream and plays through sounddevice with live amplitude hooks."""
        try:
            # 1. Fetch raw MP3 chunks asynchronously
            async def _fetch():
                comm = edge_tts.Communicate(
                    text,
                    self._voice_name,
                    rate=self._rate,
                    pitch=self._pitch
                )
                buf = bytearray()
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        buf.extend(chunk["data"])
                return bytes(buf)

            loop = asyncio.new_event_loop()
            try:
                mp3_bytes = loop.run_until_complete(asyncio.wait_for(_fetch(), timeout=12.0))
            finally:
                loop.close()

            if not mp3_bytes or self._stop_requested:
                return False

            # 2. Decode MP3 bytes into float32 samples using miniaudio
            decoded = miniaudio.decode(
                mp3_bytes,
                output_format=miniaudio.SampleFormat.FLOAT32,
                nchannels=1
            )
            samples = np.array(decoded.samples, dtype=np.float32)
            sample_rate = decoded.sample_rate

            if len(samples) == 0:
                return False

            # 3. Stream through sounddevice with buffered chunks to prevent robotic stutter
            chunk_size = 2048
            total_samples = len(samples)
            current_idx = 0

            with sd.OutputStream(
                samplerate=sample_rate,
                channels=1,
                dtype="float32",
                blocksize=chunk_size,
                latency="high"
            ) as out_stream:
                while current_idx < total_samples and not self._stop_requested:
                    chunk = samples[current_idx : current_idx + chunk_size]
                    if len(chunk) < chunk_size:
                        chunk = np.pad(chunk, (0, chunk_size - len(chunk)))

                    # Calculate RMS energy for visualizer
                    rms = float(np.sqrt(np.mean(chunk**2)))
                    scaled_level = min(1.0, rms * 7.5)
                    self._notify_viseme(scaled_level)

                    out_stream.write(chunk)
                    current_idx += chunk_size

            self._notify_viseme(0.0)
            return True
        except Exception as exc:
            print(f"[VoiceEngine] Edge-TTS error: {exc}")
            return False

    def _speak_pyttsx3(self, text: str) -> None:
        """Fallback local SAPI speech."""
        if not HAVE_PYTTSX3:
            return
        com_inited = False
        try:
            import pythoncom
            pythoncom.CoInitialize()
            com_inited = True
        except Exception:
            pass
        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 165)
            engine.setProperty("volume", 1.0)

            # Try choosing a pleasant voice
            voices = engine.getProperty("voices")
            for v in voices:
                v_name = v.name.lower()
                if "george" in v_name or "david" in v_name or "mark" in v_name:
                    engine.setProperty("voice", v.id)
                    break

            # Pulse visualizer during speech
            words = text.split()
            duration = max(0.6, len(words) * 0.28)
            start_t = time.time()

            def _vis_sim():
                while time.time() - start_t < duration and not self._stop_requested:
                    env = 0.3 + 0.7 * abs(np.sin((time.time() - start_t) * 9.0))
                    self._notify_viseme(float(env))
                    time.sleep(0.035)
                self._notify_viseme(0.0)

            threading.Thread(target=_vis_sim, daemon=True).start()
            engine.say(text)
            engine.runAndWait()
        except Exception as exc:
            print(f"[VoiceEngine] pyttsx3 fallback error: {exc}")
        finally:
            if com_inited:
                try:
                    import pythoncom
                    pythoncom.CoUninitialize()
                except Exception:
                    pass


# Global Singleton instance
GLOBAL_VOICE = VoiceEngine()
