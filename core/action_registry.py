"""
JARVIS - Action Registry & Tool Dispatcher
Dynamic auto-discovery of actions and plugins with unified tool schema translation and safe execution.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import importlib.util
import inspect
import os
import sys
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional


@dataclass
class ToolExecutionResult:
    status: str  # "done", "unverified", "failed"
    message: str
    data: Optional[Any] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "message": self.message,
            "data": self.data
        }


@dataclass
class RegisteredTool:
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable
    source_file: str
    is_plugin: bool = False


class ActionRegistry:
    """Discovers, validates, and dispatches calls to autonomous action modules."""

    def __init__(self):
        self._tools: Dict[str, RegisteredTool] = {}
        self._actions_dir = Path(__file__).resolve().parent.parent / "actions"
        self._plugins_dir = Path(__file__).resolve().parent.parent / "plugins"

    def register_tool(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        handler: Callable,
        source_file: str = "inline",
        is_plugin: bool = False
    ) -> None:
        """Manually registers a tool definition."""
        self._tools[name] = RegisteredTool(
            name=name,
            description=description,
            parameters=parameters,
            handler=handler,
            source_file=source_file,
            is_plugin=is_plugin
        )

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def discover_all(self) -> int:
        """Scans actions/ and plugins/ directories for TOOL_DEFINITION declarations."""
        count = 0
        count += self._scan_directory(self._actions_dir, is_plugin=False)
        count += self._scan_directory(self._plugins_dir, is_plugin=True)
        return count

    def _scan_directory(self, dir_path: Path, is_plugin: bool) -> int:
        found = 0
        if not dir_path.exists():
            return 0

        for file_path in dir_path.glob("*.py"):
            if file_path.name.startswith(("_", ".")):
                continue
            try:
                mod_name = f"dynamic_{file_path.stem}"
                spec = importlib.util.spec_from_file_location(mod_name, file_path)
                if not spec or not spec.loader:
                    continue
                module = importlib.util.module_from_spec(spec)
                sys.modules[mod_name] = module
                spec.loader.exec_module(module)

                # Look for TOOL_DEFINITION or TOOL
                defn = getattr(module, "TOOL_DEFINITION", None) or getattr(module, "TOOL", None)
                if isinstance(defn, dict) and "name" in defn and "handler" in defn:
                    self.register_tool(
                        name=defn["name"],
                        description=defn.get("description", ""),
                        parameters=defn.get("parameters", {"type": "OBJECT", "properties": {}}),
                        handler=defn["handler"],
                        source_file=str(file_path),
                        is_plugin=is_plugin
                    )
                    found += 1
                elif isinstance(defn, list):
                    for sub in defn:
                        if isinstance(sub, dict) and "name" in sub and "handler" in sub:
                            self.register_tool(
                                name=sub["name"],
                                description=sub.get("description", ""),
                                parameters=sub.get("parameters", {"type": "OBJECT", "properties": {}}),
                                handler=sub["handler"],
                                source_file=str(file_path),
                                is_plugin=is_plugin
                            )
                            found += 1
            except Exception as exc:
                print(f"[ActionRegistry] Error scanning {file_path.name}: {exc}")
        return found

    def get_tool(self, name: str) -> Optional[RegisteredTool]:
        return self._tools.get(name)

    def list_tools(self) -> List[RegisteredTool]:
        return list(self._tools.values())

    def export_gemini_declarations(self) -> List[Dict[str, Any]]:
        """Converts registered tools to Gemini FunctionDeclaration format."""
        decls = []
        for tool in self._tools.values():
            decls.append({
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters
            })
        return decls

    def export_openai_tools(self) -> List[Dict[str, Any]]:
        """Converts registered tools to OpenAI tools standard schema."""
        tools = []
        for tool in self._tools.values():
            tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters
                }
            })
        return tools

    def execute_tool(self, name: str, arguments: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> ToolExecutionResult:
        """Executes a tool by name with signature auto-injection and error wrapping."""
        if len(self._tools) == 0:
            self.discover_all()

        tool = self.get_tool(name)
        if not tool:
            return ToolExecutionResult(
                status="failed",
                message=f"Action '{name}' is not recognized in JARVIS registry."
            )

        try:
            handler = tool.handler
            sig = inspect.signature(handler)
            kw = {}
            for param_name in sig.parameters:
                if param_name in arguments:
                    kw[param_name] = arguments[param_name]
                elif param_name == "parameters":
                    kw["parameters"] = arguments
                elif context and param_name in context:
                    kw[param_name] = context[param_name]

            # If the handler accepts a single kwargs or generic args
            if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values()):
                kw.update(arguments)

            # If nothing matched and there is at least one parameter, pass arguments to the first parameter
            if not kw and len(sig.parameters) >= 1:
                first_param = list(sig.parameters.keys())[0]
                kw[first_param] = arguments

            res = handler(**kw)
            if isinstance(res, ToolExecutionResult):
                return res
            elif isinstance(res, dict) and "status" in res:
                return ToolExecutionResult(
                    status=res.get("status", "done"),
                    message=res.get("message", "Executed successfully"),
                    data=res.get("data")
                )
            elif isinstance(res, str):
                import re
                st = "done"
                msg = res
                if res.startswith("status=failed"):
                    st = "failed"
                    m = re.search(r'reason="([^"]+)"', res)
                    if m:
                        msg = m.group(1)
                elif res.startswith("status=unverified"):
                    st = "unverified"
                    m = re.search(r'message="([^"]+)"', res)
                    if m:
                        msg = m.group(1)
                elif res.startswith("status=done"):
                    st = "done"
                    m = re.search(r'message="([^"]+)"', res)
                    if m:
                        msg = m.group(1)
                return ToolExecutionResult(
                    status=st,
                    message=msg,
                    data=res
                )
            else:
                return ToolExecutionResult(
                    status="done",
                    message=str(res) if res is not None else "Operation confirmed.",
                    data=res
                )
        except Exception as exc:
            traceback.print_exc()
            return ToolExecutionResult(
                status="failed",
                message=f"Error executing action '{name}': {str(exc)}"
            )


# Global Singleton instance
GLOBAL_REGISTRY = ActionRegistry()
