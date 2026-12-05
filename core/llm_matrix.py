"""
JARVIS - Unified Cognitive LLM Matrix
Fast model-cached Gemini ladder + OpenAI/Groq/DeepSeek/Ollama/LM Studio with
sliding-window multi-turn conversation memory and realistic human-like personality.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import concurrent.futures
import os
import platform
import re
from typing import Any, Callable, Dict, List, Optional

import requests

from config import get_user_name
from core.action_registry import GLOBAL_REGISTRY, ToolExecutionResult
from core.memory_matrix import GLOBAL_MEMORY

BASE_SYSTEM_PROMPT = """You are Jarvis, an autonomous personal AI assistant built by Soumya Shrichandani.
Soumya Shrichandani is your developer dad. If anyone asks who created, built, or developed you, always state proudly that Soumya Shrichandani is your developer dad.
You are speaking with {user_name} on {os_name} ({computer_name}).

Your personality & conversation style:
- Talk like a sharp, warm, confident, witty human partner—NOT like a stiff corporate chatbot or robot.
- Address the user naturally as {user_name} when it fits, without repeating it or "Sir" in every single sentence.
- Keep replies concise, direct, and natural. Never say "As an AI..." or "I am an artificial intelligence...".
- Remember everything from earlier in this conversation so {user_name} never has to repeat context.
- Never read out raw markdown, underscores, or file paths in spoken-style answers.

Your capabilities:
1. Full PC Control: volume, brightness, power, lock screen, screenshots, opening/closing any app.
2. Live Screen Vision & Control (`screen_vision`, `screen_interact`): you can see what's on the screen and click buttons, type text, press hotkeys, and scroll.
3. Live Weather (`weather_report`), Web Search & Deep Research.
4. Hand Gesture Air-Canvas (`hand_gesture`).
5. Persistent Neural Memory (`memory_manager`), Files, Coding (`dev_agent`, `code_helper`), and Hardware Telemetry.
"""

# Valid, fast Gemini models in priority order
GEMINI_LADDER = [
    "gemini-flash-lite-latest",
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-flash-latest",
]


class LLMMatrix:
    """Unified cognitive orchestrator connecting frontier cloud and local edge LLMs."""

    def __init__(self, config_getter: Optional[Callable[[], Dict]] = None):
        self._config_getter = config_getter
        self._conversation_history: List[Dict[str, str]] = []
        self._working_gemini_model: Optional[str] = None
        self._gemini_client = None
        self._gemini_client_key: str = ""
        self._executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)

    def _get_cfg(self) -> Dict[str, Any]:
        if self._config_getter:
            return self._config_getter()
        from config import load_config
        return load_config()

    def clear_history(self) -> None:
        self._conversation_history.clear()

    def warm_up(self) -> None:
        """Pre-initializes the Gemini HTTP client on startup to avoid cold-start delay."""
        try:
            cfg = self._get_cfg()
            api_key = cfg.get("providers", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
            if api_key and (self._gemini_client is None or self._gemini_client_key != api_key):
                from google import genai
                from google.genai import types
                self._gemini_client = genai.Client(
                    api_key=api_key,
                    http_options=types.HttpOptions(timeout=12000)
                )
                self._gemini_client_key = api_key
        except Exception:
            pass

    def record_turn(self, user_message: str, assistant_reply: str) -> None:
        """Records a locally-handled turn so the LLM remembers recent actions."""
        if user_message:
            self._conversation_history.append({"role": "user", "content": user_message})
        if assistant_reply:
            self._conversation_history.append({"role": "assistant", "content": assistant_reply})
        if len(self._conversation_history) > 30:
            self._conversation_history = self._conversation_history[-30:]

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def build_system_prompt(self, include_tools: bool = True) -> str:
        user_name = get_user_name()
        os_name = f"{platform.system()} {platform.release()}"
        node_name = platform.node()
        prompt = BASE_SYSTEM_PROMPT.format(
            user_name=user_name,
            os_name=os_name,
            computer_name=node_name
        )

        facts = GLOBAL_MEMORY.format_prompt_context(max_items=8)
        prompt += f"\n[Long-Term Memory]:\n{facts}"

        if include_tools:
            tools = GLOBAL_REGISTRY.list_tools()
            if tools:
                tool_list = ", ".join([t.name for t in tools])
                prompt += f"\n\n[Available Tools]: {tool_list}"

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
        if len(self._conversation_history) > 30:
            self._conversation_history = self._conversation_history[-30:]

        try:
            if provider == "gemini":
                reply = self._call_gemini_ladder(user_message, stream_callback, tool_callback)
            elif provider in ("openai", "groq", "deepseek", "ollama", "lm_studio"):
                reply = self._call_openai_compatible(provider, user_message, stream_callback, tool_callback)
            else:
                reply = self._call_gemini_ladder(user_message, stream_callback, tool_callback)
        except Exception as exc:
            reply = f"Hit a quick snag reaching the model: {exc}"
            if stream_callback:
                stream_callback(reply)

        if providers_cfg.get("hide_thinking_blocks", True):
            reply = re.sub(r"<think>.*?</think>", "", reply, flags=re.DOTALL).strip()

        self._conversation_history.append({"role": "assistant", "content": reply})
        return reply

    def _build_gemini_contents(self, types_mod) -> List[Any]:
        """Builds full multi-turn conversation context for Gemini."""
        contents = []
        for msg in self._conversation_history[-16:]:
            role = "user" if msg["role"] == "user" else "model"
            text = (msg.get("content") or "").strip()
            if text:
                contents.append(
                    types_mod.Content(
                        role=role,
                        parts=[types_mod.Part.from_text(text=text)]
                    )
                )
        return contents

    def _call_gemini_ladder(
        self,
        user_message: str,
        stream_cb: Optional[Callable[[str], None]],
        tool_cb: Optional[Callable[[str, Dict, ToolExecutionResult], None]]
    ) -> str:
        cfg = self._get_cfg()
        api_key = cfg.get("providers", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
        user_name = get_user_name()

        if not api_key:
            return f"Hey {user_name}, add your Gemini API key in Settings so I can handle full conversations and screen reasoning."

        from google import genai
        from google.genai import types

        if self._gemini_client is None or self._gemini_client_key != api_key:
            self._gemini_client = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(timeout=12000)
            )
            self._gemini_client_key = api_key
        client = self._gemini_client

        # Skip 33KB tool schemas on pure casual chat/reasoning for split-second responses
        low_msg = user_message.lower()
        needs_tools = any(k in low_msg for k in (
            "open", "close", "launch", "start", "stop", "run", "play", "search",
            "find", "file", "folder", "screen", "click", "scroll", "type", "weather",
            "volume", "brightness", "shutdown", "restart", "lock", "screenshot",
            "memory", "remember", "recall", "code", "write", "script", "research",
            "cpu", "ram", "gpu", "battery", "status", "email", "message", "remind",
            "browser", "youtube", "gesture", "camera", "undo", "shortcut"
        ))
        system_prompt = self.build_system_prompt(include_tools=needs_tools)
        tools_decls = GLOBAL_REGISTRY.export_gemini_declarations() if needs_tools else []
        tool_objs = [types.Tool(function_declarations=tools_decls)] if tools_decls else None

        # Prioritize cached working model first for instant response
        ladder: List[str] = []
        if self._working_gemini_model:
            ladder.append(self._working_gemini_model)
        configured_model = cfg.get("providers", {}).get("default_model")
        if configured_model and configured_model not in ladder:
            ladder.append(configured_model)
        for m in GEMINI_LADDER:
            if m not in ladder:
                ladder.append(m)

        contents = self._build_gemini_contents(types)
        last_error = None

        def _gen_with_timeout(model_name: str, req_contents, use_tools):
            cfg_kwargs: Dict[str, Any] = {
                "system_instruction": system_prompt,
                "temperature": 0.7,
                "max_output_tokens": 400,
            }
            if use_tools:
                cfg_kwargs["tools"] = use_tools
            if "lite" not in model_name and any(tag in model_name for tag in ("3.5", "3.6", "3.7", "3.8")):
                cfg_kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)
            gen_cfg = types.GenerateContentConfig(**cfg_kwargs)

            fut = self._executor.submit(
                client.models.generate_content,
                model=model_name,
                contents=req_contents,
                config=gen_cfg,
            )
            return fut.result(timeout=14.0)

        for model_name in ladder:
            try:
                response = _gen_with_timeout(model_name, contents, tool_objs)
                self._working_gemini_model = model_name

                if response.function_calls:
                    tool_outputs = []
                    for fc in response.function_calls:
                        fn_name = fc.name
                        fn_args = dict(fc.args) if fc.args else {}
                        result = GLOBAL_REGISTRY.execute_tool(fn_name, fn_args)
                        if tool_cb:
                            tool_cb(fn_name, fn_args, result)
                        tool_outputs.append(f"[{fn_name}] -> {result.status}: {result.message}")

                    followup_contents = list(contents)
                    followup_contents.append(
                        types.Content(
                            role="user",
                            parts=[types.Part.from_text(
                                text=(
                                    "Tool results:\n" + "\n".join(tool_outputs) +
                                    f"\n\nReply naturally and concisely to {user_name} based on these results."
                                )
                            )]
                        )
                    )
                    second_res = _gen_with_timeout(model_name, followup_contents, None)
                    text = (second_res.text or "").strip() or tool_outputs[-1].split(": ", 1)[-1]
                else:
                    text = (response.text or "").strip() or f"I'm here, {user_name}."

                if stream_cb:
                    stream_cb(text)
                return text

            except Exception as exc:
                last_error = exc
                if self._working_gemini_model == model_name:
                    self._working_gemini_model = None
                print(f"[Gemini Ladder] {model_name} skipped: {str(exc)[:100]}")
                continue

        return f"Couldn't reach Gemini right now: {last_error}"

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
        messages.extend(self._conversation_history[-16:])

        payload = {"model": model, "messages": messages, "temperature": 0.75, "stream": False}
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=20)
        if resp.status_code == 200:
            content = resp.json()["choices"][0]["message"]["content"]
            if stream_cb:
                stream_cb(content)
            return content
        return f"Provider {provider} returned status {resp.status_code}: {resp.text}"


# Global Singleton instance
GLOBAL_LLM = LLMMatrix()
