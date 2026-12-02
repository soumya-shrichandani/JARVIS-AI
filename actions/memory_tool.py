"""
JARVIS - Autonomous Memory Tool
Enables the AI cognitive engine to store, recall, update, and inspect user facts and preferences.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

from typing import Any, Dict

from core.action_registry import ToolExecutionResult
from core.memory_matrix import GLOBAL_MEMORY


def memory_manager(action: str, content: str = "", category: str = "preferences", **kwargs) -> ToolExecutionResult:
    """
    Manages long-term personal memory.
    action: 'store', 'recall', 'list'
    content: Fact or preference to remember or search
    category: 'preferences', 'facts', 'identity', 'projects'
    """
    act = action.lower().strip()
    text = content.strip()

    if act in ("store", "save", "remember"):
        if not text:
            return ToolExecutionResult(status="failed", message="No memory content was provided to store.")
        if ":" in text and category == "preferences":
            k, _, v = text.partition(":")
            GLOBAL_MEMORY.remember(k.strip(), v.strip(), category=category)
            msg = f"Remembered {k.strip()}: {v.strip()}, Sir."
        else:
            GLOBAL_MEMORY.add_fact(text, category=category)
            msg = f"Committed to long-term memory: '{text}', Sir."
        return ToolExecutionResult(status="done", message=msg)

    elif act in ("recall", "search", "find"):
        if not text:
            return ToolExecutionResult(status="failed", message="No query provided for memory recall.")
        results = GLOBAL_MEMORY.recall(text)
        if results:
            msg = f"Found {len(results)} memory record(s):\n" + "\n".join([f"• {r}" for r in results])
            return ToolExecutionResult(status="done", message=msg, data={"results": results})
        else:
            return ToolExecutionResult(status="done", message=f"No matching memories found for '{text}', Sir.")

    elif act in ("list", "all", "show"):
        facts = GLOBAL_MEMORY.get_all_facts()
        if facts:
            msg = f"Stored facts ({len(facts)}):\n" + "\n".join([f"• {f['fact']}" for f in facts[-8:]])
            return ToolExecutionResult(status="done", message=msg, data={"facts": facts})
        return ToolExecutionResult(status="done", message="Memory is currently clear, Sir.")

    return ToolExecutionResult(status="failed", message=f"Unknown memory action: '{action}'")


TOOL_DEFINITION = {
    "name": "memory_manager",
    "description": "Stores, recalls, or lists user memories, preferences, and facts across conversations. Use when user says 'remember that...', 'recall...', 'what is my favorite...', or shares personal facts.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Action: 'store', 'recall', 'list'"
            },
            "content": {
                "type": "STRING",
                "description": "The fact, preference, or query to recall"
            },
            "category": {
                "type": "STRING",
                "description": "Category: 'preferences', 'facts', 'identity', 'projects'"
            }
        },
        "required": ["action"]
    },
    "handler": memory_manager
}

TOOL = TOOL_DEFINITION
