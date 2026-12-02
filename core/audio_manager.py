"""
JARVIS - Audio Hardware & Stream Manager
Low-latency input/output audio pipeline with real-time RMS visualizer streaming.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import math
import threading
import time
from typing import Callable, List, Optional, Tuple

import numpy as np
try:
    import sounddevice as sd
    HAVE_SOUNDDEVICE = True
except ImportError:
    HAVE_SOUNDDEVICE = False


class AudioManager:
    """Manages audio hardware selection, live VU meters, and input streaming."""

    def __init__(self, sample_rate: int = 16000, block_size: int = 512):
        self.sample_rate = sample_rate
        self.block_size = block_size
        self._is_recording = False
        self._is_muted = False
        self._stream: Optional[Any] = None
        self._level_callbacks: List[Callable[[float], None]] = []
        self._audio_data_callbacks: List[Callable[[np.ndarray], None]] = []
        self._current_level: float = 0.0
        self._lock = threading.Lock()
        self._input_device_idx: Optional[int] = None
        self._output_device_idx: Optional[int] = None

    def add_level_callback(self, cb: Callable[[float], None]) -> None:
        """Register listener for 0.0 - 1.0 audio amplitude meter."""
        self._level_callbacks.append(cb)

    def add_data_callback(self, cb: Callable[[np.ndarray], None]) -> None:
        """Register listener for raw PCM audio blocks."""
        self._audio_data_callbacks.append(cb)

    def set_muted(self, muted: bool) -> None:
        """Toggles microphone mute state."""
        self._is_muted = muted

    @property
    def is_muted(self) -> bool:
        return self._is_muted

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def list_devices(self) -> Tuple[List[dict], List[dict]]:
        """Returns lists of available input and output devices."""
        if not HAVE_SOUNDDEVICE:
            return [], []
        try:
            devices = sd.query_devices()
            inputs = []
            outputs = []
            for idx, dev in enumerate(devices):
                name = dev.get("name", f"Device #{idx}")
                if dev.get("max_input_channels", 0) > 0:
                    inputs.append({"index": idx, "name": name, "hostapi": dev.get("hostapi")})
                if dev.get("max_output_channels", 0) > 0:
                    outputs.append({"index": idx, "name": name, "hostapi": dev.get("hostapi")})
            return inputs, outputs
        except Exception as exc:
            print(f"[AudioManager] Device query error: {exc}")
            return [], []

    def set_devices(self, input_name: str = "", output_name: str = "") -> None:
        """Selects hardware audio endpoints by substring match."""
        if not HAVE_SOUNDDEVICE:
            return
        inputs, outputs = self.list_devices()
        if input_name:
            for dev in inputs:
                if input_name.lower() in dev["name"].lower():
                    self._input_device_idx = dev["index"]
                    break
        if output_name:
            for dev in outputs:
                if output_name.lower() in dev["name"].lower():
                    self._output_device_idx = dev["index"]
                    break

    def _audio_callback(self, indata, frames, time_info, status):
        """High-frequency callback processing incoming audio buffers."""
        if status:
            pass  # Overflow or underflow
        if self._is_muted:
            self._current_level = 0.0
            return

        # Calculate Root Mean Square (RMS) amplitude
        pcm_data = indata[:, 0]
        rms = np.sqrt(np.mean(pcm_data**2)) if len(pcm_data) > 0 else 0.0
        # Smooth and scale to a dynamic visual range 0.0 to 1.0
        scaled_level = min(1.0, float(rms * 12.0))
        self._current_level = scaled_level

        for cb in self._level_callbacks:
            try:
                cb(scaled_level)
            except Exception:
                pass

        for cb in self._audio_data_callbacks:
            try:
                cb(pcm_data.copy())
            except Exception:
                pass

    def start_stream(self) -> bool:
        """Starts real-time microphone capture."""
        if not HAVE_SOUNDDEVICE or self._is_recording:
            return False
        try:
            self._stream = sd.InputStream(
                samplerate=self.sample_rate,
                blocksize=self.block_size,
                device=self._input_device_idx,
                channels=1,
                dtype="float32",
                callback=self._audio_callback
            )
            self._stream.start()
            self._is_recording = True
            return True
        except Exception as exc:
            print(f"[AudioManager] Start stream failed: {exc}")
            return False

    def stop_stream(self) -> None:
        """Stops audio capture stream."""
        self._is_recording = False
        if self._stream is not None:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:
                pass
            self._stream = None


# Global Singleton instance
GLOBAL_AUDIO_MANAGER = AudioManager()
