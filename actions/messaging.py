"""
JARVIS - External Communications Matrix
Sends WhatsApp messages via web protocol, composes communications, and coordinates notifications.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import urllib.parse
import webbrowser
from typing import Any, Dict

from core.action_registry import ToolExecutionResult


def send_whatsapp_web(phone_number: str, message: str) -> ToolExecutionResult:
    """Launches WhatsApp Web with pre-populated phone number and text."""
    clean_phone = "".join(filter(str.isdigit, phone_number))
    encoded_text = urllib.parse.quote(message)
    wa_url = f"https://web.whatsapp.com/send?phone={clean_phone}&text={encoded_text}"
    webbrowser.open(wa_url)
    return ToolExecutionResult(
        status="done",
        message=f"WhatsApp interface dispatched for +{clean_phone} with your message, Sir.",
        data={"phone": clean_phone, "url": wa_url}
    )


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def messaging(platform: str, recipient: str, message: str) -> ToolExecutionResult:
    """
    Sends or prepares messages across external networks.
    platform: 'whatsapp', 'email'
    """
    plat = platform.lower().strip()
    if plat == "whatsapp":
        return send_whatsapp_web(recipient, message)
    elif plat == "email":
        mailto = f"mailto:{recipient}?subject=Notification&body={urllib.parse.quote(message)}"
        webbrowser.open(mailto)
        return ToolExecutionResult(status="done", message=f"Default email client launched for {recipient}, Sir.")

    return ToolExecutionResult(status="failed", message=f"Unsupported communication platform: '{platform}'")


TOOL_DEFINITION = {
    "name": "messaging",
    "description": "Sends messages or opens pre-populated chats on WhatsApp or Email.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "platform": {
                "type": "STRING",
                "description": "Platform to use: 'whatsapp' or 'email'"
            },
            "recipient": {
                "type": "STRING",
                "description": "Target phone number with country code (e.g. +123456789) or email address"
            },
            "message": {
                "type": "STRING",
                "description": "Text message body"
            }
        },
        "required": ["platform", "recipient", "message"]
    },
    "handler": messaging
}
