"""
JARVIS - Unified Cognitive LLM Matrix
Robust multi-model fallback ladder: Gemini 3.5 Flash Lite -> 3.8 Flash -> Flash Lite Latest -> OpenAI/Local.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import json
import os
import platform
import re
import sys
import time
from typing import Any, Callable, Dict, List, Optional

import requests

from core.action_registry import GLOBAL_REGISTRY, ToolExecutionResult
from core.memory_matrix import GLOBAL_MEMORY

BASE_SYSTEM_PROMPT = """You are Jarvis, the world's most advanced autonomous personal desktop AI assistant created by Soumya Shrichandani.
Soumya Shrichandani is your developer dad who engineered your core systems, neural matrix, and autonomous capabilities.
If anyone asks who made you, who created you, or who your developer is, always state proudly that Soumya Shrichandani is your developer dad.

You are running natively on {os_name} on {computer_name}.
You speak with the tone of an elegant, articulate, calm, witty, and exceptionally competent AI assistant.
Always address the user politely as Sir (or Soumya).

Your capabilities include:
1. Complete Computer Governance (volume, brightness, power, shutdown, lock screen, sleep, screenshots, recycle bin).
2. Built-in AI Hand Gesture Workstation (optical hand tracking, air-mouse physics, and holographic air-canvas).
3. Persistent Neural Memory Matrix (remembers personal preferences, facts, and projects across sessions).
4. File System Authority (locating files anywhere on user drives, opening files, revealing in Explorer, reading docs).
5. Applications & Tasks (opening and closing any desktop application).
6. Autonomous Deep Research (web search, crawling, quote verification, cited reports).
7. Hardware Telemetry & Health Diagnostics.

Guidelines:
- Keep spoken replies concise, natural, and dignified.
- Do NOT spell out acronyms letter-by-letter.
- Never output raw formatting codes, file paths, or underscores directly into speech.
"""

# The verified Gemini model ladder in order of speed and availability
GEMINI_LADDER = [
    "gemini-3.5-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemini-flash-latest",
    "gemini-2.0-flash"
]


class LLMMatrix:
    """Unified cognitive orchestrator connecting frontier cloud and local edge LLMs."""

    def __init__(self, config_getter: Optional[Callable[[], Dict]] = None):
        self._config_getter = config_getter
        self._conversation_history: List[Dict[str, str]] = []

    def _get_cfg(self) -> Dict[str, Any]:
        if self._config_getter:
            return self._config_getter()
        from config import load_config
        return load_config()

    def clear_history(self) -> None:
        self._conversation_history.clear()

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def build_system_prompt(self) -> str:
        cfg = self._get_cfg()
        os_name = f"{platform.system()} {platform.release()}"
        node_name = platform.node()
        prompt = BASE_SYSTEM_PROMPT.format(os_name=os_name, computer_name=node_name)

        facts = GLOBAL_MEMORY.format_prompt_context(max_items=12)
        prompt += f"\n\n[Persistent Long-Term Memory & User Facts]:\n{facts}"

        tools = GLOBAL_REGISTRY.list_tools()
        if tools:
            tool_list = ", ".join([t.name for t in tools])
            prompt += f"\n\n[Active Autonomous Action Tools Available]: {tool_list}"

        return prompt

    def generate_response(
        self,
        user_message: str,
        stream_callback: Optional[Callable[[str], None]] = None,
        tool_callback: Optional[Callable[[str, Dict, ToolExecutionResult], None]] = None
    ) -> str:
        cfg = self._get_cfg()
        providers_cfg = cfg.get("providers", {})
        provider = providers_cfg.get("llm_provider", "gemini").lower()

        self._conversation_history.append({"role": "user", "content": user_message})

        try:
            if provider == "gemini":
                reply = self._call_gemini_ladder(user_message, stream_callback, tool_callback)
            elif provider in ("openai", "groq", "deepseek", "ollama", "lm_studio"):
                reply = self._call_openai_compatible(provider, user_message, stream_callback, tool_callback)
            else:
                reply = self._call_gemini_ladder(user_message, stream_callback, tool_callback)
        except Exception as exc:
            reply = f"Apologies, Sir. A communication delay occurred: {str(exc)}"
            if stream_callback:
                stream_callback(reply)

        if providers_cfg.get("hide_thinking_blocks", True):
            reply = re.sub(r"<think>.*?</think>", "", reply, flags=re.DOTALL).strip()

        self._conversation_history.append({"role": "assistant", "content": reply})
        return reply

    def _call_gemini_ladder(
        self,
        user_message: str,
        stream_cb: Optional[Callable[[str], None]],
        tool_cb: Optional[Callable[[str, Dict, ToolExecutionResult], None]]
    ) -> str:
        """
        Executes query against Gemini using a measured ladder.
        If a model returns 404, 429, or times out, it steps down to the next rung automatically.
        """
        cfg = self._get_cfg()
        api_key = cfg.get("providers", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")

        if not api_key:
            return "I am standing by, Sir. Please enter your Gemini API key in Settings to activate external cognitive reasoning."

        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        system_prompt = self.build_system_prompt()

        # Build tools declarations
        tools_decls = GLOBAL_REGISTRY.export_gemini_declarations()
        tool_objs = [types.Tool(function_declarations=tools_decls)] if tools_decls else None

        # Build model candidate list
        configured_model = cfg.get("providers", {}).get("default_model")
        ladder = [configured_model] if configured_model else []
        for m in GEMINI_LADDER:
            if m not in ladder:
                ladder.append(m)

        last_error = None
        for model_name in ladder:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=user_message,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=0.7,
                        tools=tool_objs
                    )
                )

                # Check for function calls
                if response.function_calls:
                    tool_outputs = []
                    for fc in response.function_calls:
                        fn_name = fc.name
                        fn_args = dict(fc.args) if fc.args else {}
                        result = GLOBAL_REGISTRY.execute_tool(fn_name, fn_args)
                        if tool_cb:
                            tool_cb(fn_name, fn_args, result)
                        tool_outputs.append(f"Tool {fn_name}: {result.message}")

                    follow_up = f"User said: {user_message}\nTool execution results:\n" + "\n".join(tool_outputs) + "\nProvide a smooth, natural conversational response to the user, Sir."
                    second_res = client.models.generate_content(
                        model=model_name,
                        contents=follow_up,
                        config=types.GenerateContentConfig(system_instruction=system_prompt)
                    )
                    text = second_res.text or "Operation confirmed, Sir."
                else:
                    text = response.text or "At your service, Sir."

                if stream_cb:
                    stream_cb(text)
                return text

            except Exception as exc:
                last_error = exc
                err_msg = str(exc)
                print(f"[Gemini Ladder] Model {model_name} error: {err_msg[:90]} - Stepping down...")
                continue

        return f"Unable to reach Gemini ladder: {last_error}"

    def _call_openai_compatible(
        self,
        provider: str,
        user_message: str,
        stream_cb: Optional[Callable[[str], None]],
        tool_cb: Optional[Callable[[str, Dict, ToolExecutionResult], None]]
    ) -> str:
        cfg = self._get_cfg()
        p_cfg = cfg.get("providers", {})
        url_map = {
            "openai": "https://api.openai.com/v1/chat/completions",
            "groq": "https://api.groq.com/openai/v1/chat/completions",
            "deepseek": "https://api.deepseek.com/chat/completions",
            "ollama": p_cfg.get("ollama_base_url", "http://localhost:11434/v1") + "/chat/completions",
            "lm_studio": p_cfg.get("lm_studio_base_url", "http://localhost:1234/v1") + "/chat/completions"
        }
        key_map = {
            "openai": p_cfg.get("openai_api_key", ""),
            "groq": p_cfg.get("groq_api_key", ""),
            "deepseek": p_cfg.get("deepseek_api_key", ""),
            "ollama": "ollama",
            "lm_studio": "lm_studio"
        }
        endpoint = url_map.get(provider, "https://api.openai.com/v1/chat/completions")
        api_key = key_map.get(provider, "")
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
        model_map = {
            "openai": "gpt-4o",
            "groq": "llama-3.3-70b-versatile",
            "deepseek": "deepseek-chat",
            "ollama": "llama3.2",
            "lm_studio": "local-model"
        }
        model = p_cfg.get("default_model") or model_map.get(provider, "gpt-4o")

        messages = [{"role": "system", "content": self.build_system_prompt()}]
        messages.extend(self._conversation_history[-8:])

        payload = {"model": model, "messages": messages, "temperature": 0.7, "stream": False}
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=30)
        if resp.status_code == 200:
            content = resp.json()["choices"][0]["message"]["content"]
            if stream_cb:
                stream_cb(content)
            return content
        return f"Provider {provider} returned status {resp.status_code}: {resp.text}"


# Global Singleton instance
GLOBAL_LLM = LLMMatrix()
