"""
JARVIS - Real-Time Speech Recognition Engine
Continuous voice listening, Push-to-Talk gating, and multi-lingual voice transcription.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import io
import queue
import threading
import time
from typing import Callable, List, Optional

try:
    import speech_recognition as sr
    HAVE_SR = True
except ImportError:
    HAVE_SR = False


class STTEngine:
    """Manages microphone listening, energy thresholds, and speech transcription."""

    def __init__(self):
        self._recognizer = sr.Recognizer() if HAVE_SR else None
        if self._recognizer:
            self._recognizer.energy_threshold = 250
            self._recognizer.dynamic_energy_threshold = True
            self._recognizer.dynamic_energy_adjustment_damping = 0.15
            self._recognizer.dynamic_energy_ratio = 1.5
            self._recognizer.pause_threshold = 0.75
            self._recognizer.non_speaking_duration = 0.4

        self._is_listening = False
        self._is_paused = False
        self._is_muted = False
        self._ptt_active = False
        self._transcript_callbacks: List[Callable[[str], None]] = []
        self._listening_state_callbacks: List[Callable[[bool], None]] = []
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()

    def add_transcript_callback(self, cb: Callable[[str], None]) -> None:
        """Register callback for transcribed user speech."""
        self._transcript_callbacks.append(cb)

    def add_state_callback(self, cb: Callable[[bool], None]) -> None:
        """Register callback for listening state toggle."""
        self._listening_state_callbacks.append(cb)

    def set_paused(self, paused: bool) -> None:
        """Pauses STT listening (e.g. while JARVIS is speaking to avoid self-echo)."""
        self._is_paused = paused

    def set_muted(self, muted: bool) -> None:
        """Mutes/unmutes STT microphone capture."""
        self._is_muted = muted

    def set_push_to_talk(self, active: bool) -> None:
        """Enables microphone reception while PTT key is held."""
        self._ptt_active = active

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def start(self) -> bool:
        """Begins background voice capture thread."""
        if not HAVE_SR or self._is_listening:
            return False
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
        self._is_listening = True
        self._notify_state(True)
        return True

    def stop(self) -> None:
        """Stops background voice capture."""
        self._stop_event.set()
        self._is_listening = False
        self._notify_state(False)

    def _notify_state(self, active: bool) -> None:
        for cb in self._listening_state_callbacks:
            try:
                cb(active)
            except Exception:
                pass

    def _notify_transcript(self, text: str) -> None:
        clean = text.strip()
        if not clean:
            return
        for cb in self._transcript_callbacks:
            try:
                cb(clean)
            except Exception as exc:
                print(f"[STTEngine] Callback error: {exc}")

    def _listen_loop(self) -> None:
        """Continuous audio listener loop with adaptive ambient calibration."""
        try:
            with sr.Microphone() as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.6)
                # Prevent high ambient noise from locking out normal speech
                self._recognizer.energy_threshold = min(max(self._recognizer.energy_threshold, 150), 450)
                print(f"[STTEngine] Microphone calibrated (energy_threshold={self._recognizer.energy_threshold:.1f})")

                while not self._stop_event.is_set():
                    if self._is_paused or self._is_muted:
                        time.sleep(0.1)
                        continue

                    # Keep dynamic threshold bounded so it never drifts deaf
                    if self._recognizer.energy_threshold > 750:
                        self._recognizer.energy_threshold = 350

                    try:
                        audio = self._recognizer.listen(source, timeout=1.5, phrase_time_limit=12.0)
                        if self._is_paused or self._is_muted:
                            continue

                        # Perform recognition
                        text = self._recognizer.recognize_google(audio)
                        if text:
                            self._notify_transcript(text)
                    except sr.WaitTimeoutError:
                        continue
                    except sr.UnknownValueError:
                        continue
                    except sr.RequestError as exc:
                        print(f"[STTEngine] Google STT request error: {exc}")
                        time.sleep(0.5)
                    except Exception as exc:
                        print(f"[STTEngine] Listen iteration error: {exc}")
                        time.sleep(0.2)
        except Exception as exc:
            print(f"[STTEngine] Listener thread encountered error: {exc}")
        finally:
            self._is_listening = False
            self._notify_state(False)


# Global Singleton instance
GLOBAL_STT = STTEngine()
