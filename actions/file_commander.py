"""
JARVIS - Fast File Intelligence & Commander Engine
Lightning-fast file location across Desktop, Documents, Downloads, and drives in milliseconds.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.action_registry import ToolExecutionResult
from core.safety_gate import GLOBAL_SAFETY_GATE
from core.undo_system import GLOBAL_UNDO

try:
    from send2trash import send2trash
    HAVE_TRASH = True
except ImportError:
    HAVE_TRASH = False

IGNORE_DIRS = {
    "node_modules", ".git", ".vscode", "venv", ".venv", "appdata",
    "site-packages", "__pycache__", "$recycle.bin", "system volume information",
    "windows", "program files", "program files (x86)"
}


def _search_files_fast(query: str, root_dir: Optional[Path] = None, max_results: int = 6) -> List[Path]:
    """Blazing fast prioritized search across key user locations first."""
    clean = query.strip().lower()
    matches: List[Path] = []
    home = Path.home()

    # Phase 1: High-priority immediate user directories (Desktop, Downloads, Documents)
    immediate_dirs = [
        home / "Desktop",
        home / "Downloads",
        home / "Documents"
    ]

    for fdir in immediate_dirs:
        if not fdir.exists():
            continue
        try:
            for item in fdir.rglob(f"*{clean}*"):
                if any(part.lower() in IGNORE_DIRS or part.startswith(".") for part in item.parts):
                    continue
                matches.append(item)
                if len(matches) >= max_results:
                    return matches
        except Exception:
            continue

    if matches:
        return matches

    # Phase 2: If root_dir explicitly given or not found in top folders, search root_dir or Pictures/Videos/Projects
    secondary_dirs = [root_dir] if root_dir else [home / "Pictures", home / "Videos", Path("C:\\gg")]

    for sdir in secondary_dirs:
        if not sdir or not sdir.exists():
            continue
        try:
            for root, dirs, files in os.walk(sdir):
                dirs[:] = [d for d in dirs if d.lower() not in IGNORE_DIRS and not d.startswith(".")]
                for fname in files:
                    if clean in fname.lower():
                        matches.append(Path(root) / fname)
                        if len(matches) >= max_results:
                            return matches
        except Exception:
            continue

    return matches


def _read_document_content(file_path: Path, max_chars: int = 4000) -> str:
    ext = file_path.suffix.lower()
    if ext in (".txt", ".py", ".md", ".json", ".csv", ".log", ".yaml", ".yml", ".ini", ".cfg", ".html", ".js", ".css"):
        try:
            return file_path.read_text(encoding="utf-8", errors="replace")[:max_chars]
        except Exception as exc:
            return f"Error reading file: {exc}"

    elif ext == ".pdf":
        try:
            import pdfplumber
            parts = []
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages[:8]:
                    txt = page.extract_text()
                    if txt:
                        parts.append(txt)
            return "\n\n".join(parts)[:max_chars]
        except Exception:
            try:
                import PyPDF2
                with open(file_path, "rb") as f:
                    r = PyPDF2.PdfReader(f)
                    return "\n\n".join([p.extract_text() or "" for p in r.pages[:8]])[:max_chars]
            except Exception as exc:
                return f"Error extracting PDF: {exc}"

    elif ext == ".docx":
        try:
            import docx
            doc = docx.Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs if p.text])[:max_chars]
        except Exception as exc:
            return f"Error reading DOCX: {exc}"

    return f"Document format {ext} cannot be read as plain text."


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def file_commander(action: str, query: str = "", path: str = "", content: str = "") -> ToolExecutionResult:
    act = action.lower().strip()

    if act in ("locate", "search", "find"):
        target_root = Path(path).expanduser().resolve() if path else None
        results = _search_files_fast(query, root_dir=target_root)
        if not results:
            return ToolExecutionResult(
                status="unverified",
                message=f"I searched your drives, Sir, but found no files matching '{query}'."
            )

        lines = [f"• {p.name}  ({p.parent})" for p in results]
        return ToolExecutionResult(
            status="done",
            message=f"Located {len(results)} file(s) matching '{query}', Sir:\n\n" + "\n".join(lines),
            data={"matches": [str(p) for p in results]}
        )

    elif act == "open":
        target = Path(path).expanduser().resolve() if path else None
        if not target or not target.exists():
            matches = _search_files_fast(query or path, max_results=1)
            if matches:
                target = matches[0]
            else:
                return ToolExecutionResult(status="failed", message=f"Could not locate file to open: '{query or path}'.")

        try:
            if platform.system() == "Windows":
                os.startfile(str(target))
            else:
                subprocess.Popen(["xdg-open", str(target)])
            return ToolExecutionResult(
                status="done",
                message=f"Opened '{target.name}' in its default application, Sir.",
                data={"path": str(target)}
            )
        except Exception as exc:
            return ToolExecutionResult(status="failed", message=f"Failed to open '{target.name}': {exc}")

    elif act in ("reveal", "show_in_explorer"):
        target = Path(path).expanduser().resolve() if path else None
        if not target or not target.exists():
            matches = _search_files_fast(query or path, max_results=1)
            if matches:
                target = matches[0]
            else:
                return ToolExecutionResult(status="failed", message=f"Could not find '{query or path}' to reveal.")

        try:
            if platform.system() == "Windows":
                subprocess.Popen(f'explorer /select,"{target}"')
                return ToolExecutionResult(status="done", message=f"Revealed '{target.name}' in File Explorer, Sir.")
            return ToolExecutionResult(status="unverified", message="Reveal in explorer only supported on Windows.")
        except Exception as exc:
            return ToolExecutionResult(status="failed", message=f"Error revealing file: {exc}")

    elif act == "read":
        target = Path(path).expanduser().resolve() if path else None
        if not target or not target.exists():
            matches = _search_files_fast(query or path, max_results=1)
            if matches:
                target = matches[0]
            else:
                return ToolExecutionResult(status="failed", message=f"File not found: '{query or path}'.")

        text = _read_document_content(target)
        return ToolExecutionResult(
            status="done",
            message=f"Contents of '{target.name}':\n\n{text[:2000]}...",
            data={"content": text, "path": str(target)}
        )

    elif act in ("write", "create"):
        if not path:
            return ToolExecutionResult(status="failed", message="Please specify target file path, Sir.")
        target = Path(path).expanduser().resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return ToolExecutionResult(status="done", message=f"File created: '{target.name}', Sir.", data={"path": str(target)})

    elif act in ("delete", "remove", "trash"):
        target = Path(path).expanduser().resolve() if path else None
        if not target or not target.exists():
            matches = _search_files_fast(query or path, max_results=1)
            if matches:
                target = matches[0]
            else:
                return ToolExecutionResult(status="failed", message=f"File not found: '{query or path}'.")

        confirmed = GLOBAL_SAFETY_GATE.request_authorization(
            title=f"File Deletion: {target.name}",
            details=f"Move '{target.name}' to the Recycle Bin?"
        )
        if not confirmed:
            return ToolExecutionResult(status="failed", message="File deletion cancelled by user.")

        if HAVE_TRASH:
            send2trash(str(target))
            return ToolExecutionResult(status="done", message=f"Moved '{target.name}' to the Recycle Bin, Sir.")
        else:
            if target.is_file():
                target.unlink()
            else:
                shutil.rmtree(target)
            return ToolExecutionResult(status="done", message=f"Deleted '{target.name}', Sir.")

    elif act == "list_dir":
        target = Path(path).expanduser().resolve() if path else Path.cwd()
        if not target.is_dir():
            return ToolExecutionResult(status="failed", message=f"Path is not a directory: {path}")
        entries = [p.name + ("/" if p.is_dir() else "") for p in target.iterdir()][:30]
        return ToolExecutionResult(
            status="done",
            message=f"Directory contents of {target.name}:\n" + ", ".join(entries),
            data={"entries": entries}
        )

    return ToolExecutionResult(status="failed", message=f"Unknown file commander action: '{action}'")


TOOL_DEFINITION = {
    "name": "file_commander",
    "description": "Fast file location across user drives, opening files, revealing in Explorer, reading docs, writing files, and safe trash.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "Action: 'locate', 'open', 'reveal', 'read', 'write', 'delete', 'list_dir'"},
            "query": {"type": "STRING", "description": "Filename or keyword to locate"},
            "path": {"type": "STRING", "description": "File or folder path"},
            "content": {"type": "STRING", "description": "Content to write when action is 'write'"}
        },
        "required": ["action"]
    },
    "handler": file_commander
}
