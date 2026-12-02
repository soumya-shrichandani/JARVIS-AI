"""
JARVIS - Core Systems Package
# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""
from core.action_registry import GLOBAL_REGISTRY, ToolExecutionResult
from core.audio_manager import GLOBAL_AUDIO_MANAGER
from core.engine import GLOBAL_ENGINE
from core.llm_matrix import GLOBAL_LLM
from core.memory_matrix import GLOBAL_MEMORY
from core.safety_gate import GLOBAL_SAFETY_GATE
from core.stt_engine import GLOBAL_STT
from core.undo_system import GLOBAL_UNDO
from core.voice_engine import GLOBAL_VOICE
from core.wake_word import GLOBAL_WAKE
from core import gemini, undo, confirm, lazyimport, outcome, appidentity, code_checks
