"""
JARVIS - System Hardware Telemetry
Real-time diagnostics for CPU, GPU, RAM, Disk storage, Network throughput, and battery life.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import os
import platform
import time
from typing import Any, Dict

import psutil

from core.action_registry import ToolExecutionResult

try:
    import pynvml
    pynvml.nvmlInit()
    HAVE_NVML = True
except Exception:
    HAVE_NVML = False


def get_telemetry_snapshot() -> Dict[str, Any]:
    """Captures complete instant hardware readout."""
    # CPU
    cpu_percent = psutil.cpu_percent(interval=None)
    cpu_cores = psutil.cpu_percent(percpu=True)
    cpu_count = psutil.cpu_count(logical=True)

    # Memory
    mem = psutil.virtual_memory()
    ram_total_gb = round(mem.total / (1024**3), 1)
    ram_used_gb = round(mem.used / (1024**3), 1)
    ram_percent = mem.percent

    # Disk
    disk = psutil.disk_usage("C:\\" if platform.system() == "Windows" else "/")
    disk_total_gb = round(disk.total / (1024**3), 1)
    disk_free_gb = round(disk.free / (1024**3), 1)
    disk_percent = disk.percent

    # Battery
    battery = psutil.sensors_battery()
    battery_info = {
        "percent": battery.percent if battery else 100,
        "plugged": battery.power_plugged if battery else True
    }

    # GPU (NVIDIA if NVML available)
    gpu_info = {"name": "Integrated Graphics", "load": 0, "mem_percent": 0, "temp_c": 0}
    if HAVE_NVML:
        try:
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            gpu_name = pynvml.nvmlDeviceGetName(handle)
            if isinstance(gpu_name, bytes):
                gpu_name = gpu_name.decode("utf-8")
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            gpu_mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
            gpu_info = {
                "name": gpu_name,
                "load": util.gpu,
                "mem_percent": round((gpu_mem.used / gpu_mem.total) * 100, 1),
                "temp_c": temp
            }
        except Exception:
            pass

    return {
        "cpu_percent": cpu_percent,
        "cpu_cores": cpu_cores,
        "cpu_count": cpu_count,
        "ram_total_gb": ram_total_gb,
        "ram_used_gb": ram_used_gb,
        "ram_percent": ram_percent,
        "disk_total_gb": disk_total_gb,
        "disk_free_gb": disk_free_gb,
        "disk_percent": disk_percent,
        "gpu": gpu_info,
        "battery": battery_info,
        "timestamp": time.time()
    }


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def system_telemetry(detailed: bool = False) -> ToolExecutionResult:
    """Provides human-readable diagnostic status of system health and hardware utilization."""
    snap = get_telemetry_snapshot()
    cpu_p = snap["cpu_percent"]
    ram_p = snap["ram_percent"]
    ram_u = snap["ram_used_gb"]
    ram_t = snap["ram_total_gb"]
    disk_p = snap["disk_percent"]
    disk_f = snap["disk_free_gb"]
    gpu = snap["gpu"]

    summary = (
        f"Diagnostic Report: CPU load is at {cpu_p}%, RAM utilization is at {ram_p}% "
        f"({ram_u} GB of {ram_t} GB used). Main storage has {disk_f} GB free ({disk_p}% allocated). "
    )

    if gpu["name"] != "Integrated Graphics":
        summary += f"Dedicated GPU ({gpu['name']}) load is at {gpu['load']}% at {gpu['temp_c']}°C."

    return ToolExecutionResult(
        status="done",
        message=summary,
        data=snap
    )


TOOL_DEFINITION = {
    "name": "system_telemetry",
    "description": "Reads hardware telemetry including CPU utilization, RAM usage, GPU status, disk capacity, and battery health.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "detailed": {
                "type": "BOOLEAN",
                "description": "Whether to return detailed core-by-core telemetry data."
            }
        }
    },
    "handler": system_telemetry
}
