"""
JARVIS - Central Orchestration Engine
Coordinates instant zero-lag offline local execution, voice synthesis, sensory audio streams, and cognitive LLM ladders.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import queue
import threading
import time
from typing import Any, Callable, Dict, List, Optional

from config import get_user_name
from core.action_registry import GLOBAL_REGISTRY, ToolExecutionResult
from core.audio_manager import GLOBAL_AUDIO_MANAGER
from core.llm_matrix import GLOBAL_LLM
from core.local_commander import try_handle_local_command
from core.memory_matrix import GLOBAL_MEMORY
from core.safety_gate import GLOBAL_SAFETY_GATE
from core.stt_engine import GLOBAL_STT
from core.undo_system import GLOBAL_UNDO
from core.voice_engine import GLOBAL_VOICE
from core.wake_word import GLOBAL_WAKE


class JarvisEngine:
    """The central nervous system of JARVIS."""

    def __init__(self):
        self._is_running = False
        self._log_callbacks: List[Callable[[str, str], None]] = []
        self._status_callbacks: List[Callable[[str], None]] = []
        self._message_callbacks: List[Callable[[str, str], None]] = []
        self._tool_callbacks: List[Callable[[str, Dict, ToolExecutionResult], None]] = []
        self._lock = threading.Lock()

    def add_log_callback(self, cb: Callable[[str, str], None]) -> None:
        self._log_callbacks.append(cb)

    def add_status_callback(self, cb: Callable[[str], None]) -> None:
        self._status_callbacks.append(cb)

    def add_message_callback(self, cb: Callable[[str, str], None]) -> None:
        self._message_callbacks.append(cb)

    def add_tool_callback(self, cb: Callable[[str, Dict, ToolExecutionResult], None]) -> None:
        self._tool_callbacks.append(cb)

    def log(self, message: str, level: str = "INFO") -> None:
        timestamp = time.strftime("%H:%M:%S")
        formatted = f"[{timestamp}] [{level}] {message}"
        print(formatted)
        for cb in self._log_callbacks:
            try:
                cb(level, formatted)
            except Exception:
                pass

    def set_status(self, status: str) -> None:
        for cb in self._status_callbacks:
            try:
                cb(status)
            except Exception:
                pass

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def start(self) -> None:
        """Initializes all hardware listeners, action discovery, and background loops."""
        self._is_running = True
        self.log("Initializing JARVIS core systems (By Soumya shrichandani)...")

        # 1. Discover all tools & plugins
        tool_count = GLOBAL_REGISTRY.discover_all()
        self.log(f"Autonomous Tool Registry: {tool_count} actions successfully loaded.", "SUCCESS")

        # 2. Hook speech recognition to wake word & LLM processing
        GLOBAL_STT.add_transcript_callback(self._on_user_speech)
        GLOBAL_WAKE.add_state_callback(self._on_wake_state)

        # 3. Hook voice speaking state to pause microphone (echo prevention)
        GLOBAL_VOICE.add_speaking_callback(self._on_voice_speaking_state)

        # 4. Start audio stream & pre-warm LLM client
        GLOBAL_AUDIO_MANAGER.start_stream()
        stt_ok = GLOBAL_STT.start()
        if not stt_ok:
            self.log("Voice microphone listener could not start; text terminal remains active.", "WARN")
        threading.Thread(target=GLOBAL_LLM.warm_up, daemon=True).start()

        self.set_status("LISTENING" if GLOBAL_WAKE.is_awake else "STANDBY")
        self.log(f"JARVIS is fully operational and standing by, {get_user_name()}.", "READY")

    def stop(self) -> None:
        """Gracefully shuts down audio and background threads."""
        self._is_running = False
        GLOBAL_STT.stop()
        GLOBAL_AUDIO_MANAGER.stop_stream()
        GLOBAL_VOICE.stop()
        GLOBAL_WAKE.shutdown()
        self.set_status("OFFLINE")
        self.log("JARVIS powered down.", "SYSTEM")

    def _on_wake_state(self, is_awake: bool) -> None:
        if not GLOBAL_VOICE._is_speaking:
            self.set_status("LISTENING" if is_awake else "STANDBY (SAY 'HEY JARVIS')")

    def _on_voice_speaking_state(self, is_speaking: bool) -> None:
        """Pauses STT listening while speaking to prevent self-echo."""
        GLOBAL_STT.set_paused(is_speaking)
        if is_speaking:
            self.set_status("VOCALIZING")
        else:
            self.set_status("LISTENING" if GLOBAL_WAKE.is_awake else "STANDBY (SAY 'HEY JARVIS')")

    def _on_user_speech(self, text: str) -> None:
        """Handles spoken input from microphone."""
        self.log(f"Acoustic input detected: '{text}'", "AUDIO")

        should_process, command = GLOBAL_WAKE.process_utterance(text)
        if not should_process:
            self.log("Standby mode active: say 'Hey Jarvis' to wake.", "AUDIO")
            return

        if not command:
            self.speak(f"Yes {get_user_name()}, I'm listening.")
            return

        self.process_command(command, source="voice")

    def process_command(self, user_text: str, source: str = "text") -> None:
        """
        Main command execution pipeline.
        FIRST checks for instant local OS & hardware tasks.
        ONLY falls through to cloud cognitive models if user asks a general knowledge/creative query.
        """
        clean_input = (user_text or "").strip()
        if not clean_input:
            return

        self.log(f"Processing command [{source}]: {clean_input}", "CMD")

        # Keep awake on manual/text interaction too
        GLOBAL_WAKE.wake("command")

        # Emit user message to chat UI
        for cb in self._message_callbacks:
            try:
                cb("user", clean_input)
            except Exception:
                pass

        def tool_notify(tool_name: str, args: Dict, result: ToolExecutionResult):
            self.log(f"Executed: {tool_name} -> {result.status.upper()} ({result.message})", "TOOL")
            for cb in self._tool_callbacks:
                try:
                    cb(tool_name, args, result)
                except Exception:
                    pass

        threading.Thread(
            target=self._dispatch_worker,
            args=(clean_input, source, tool_notify),
            daemon=True
        ).start()

    def _dispatch_worker(self, user_text: str, source: str, tool_notify: Callable) -> None:
        # ── STEP 1: LOCAL COMMAND DISPATCH ──────────────────────────────────────
        try:
            local_result = try_handle_local_command(user_text, tool_notify)
            if local_result is not None:
                reply, tool_name, result = local_result
                GLOBAL_LLM.record_turn(user_text, reply)
                for cb in self._message_callbacks:
                    try:
                        cb("assistant", reply)
                    except Exception:
                        pass
                self.speak(reply)
                self.set_status("LISTENING" if GLOBAL_WAKE.is_awake else "STANDBY (SAY 'HEY JARVIS')")
                return
        except Exception as exc:
            self.log(f"Local dispatch error: {exc}", "ERROR")

        # ── STEP 2: COGNITIVE LLM MATRIX ────────────────────────────────────────
        self.set_status("THINKING")
        self._execute_cognitive_worker(user_text, source, tool_notify)

    def _execute_cognitive_worker(self, user_text: str, source: str, tool_notify: Callable) -> None:
        try:
            reply = GLOBAL_LLM.generate_response(
                user_message=user_text,
                stream_callback=None,
                tool_callback=tool_notify
            )

            for cb in self._message_callbacks:
                try:
                    cb("assistant", reply)
                except Exception:
                    pass

            self.speak(reply)
        except Exception as exc:
            err = f"Cognitive processing error: {exc}"
            self.log(err, "ERROR")
            self.speak(f"Sorry {get_user_name()}, something went wrong with that request.")
        finally:
            self.set_status("LISTENING")

    def speak(self, text: str, priority: bool = False) -> None:
        GLOBAL_VOICE.speak(text, priority=priority)


# Global Singleton instance
GLOBAL_ENGINE = JarvisEngine()
