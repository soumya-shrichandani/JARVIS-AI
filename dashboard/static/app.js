/*
JARVIS Autonomous AI - Mobile Bridge Application Logic
# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous AI System <<
# =========================================================================================
*/

const loc = window.location;
let wsUrl = (loc.protocol === "https:" ? "wss://" : "ws://") + loc.host + "/ws";
let socket = null;

function connectWebSocket() {
    try {
        socket = new WebSocket(wsUrl);

        socket.onopen = () => {
            const pill = document.getElementById("status-pill");
            pill.textContent = "ONLINE";
            pill.className = "status-pill online";
            addLog("System", "Neural link established with JARVIS Autonomous AI.");
        };

        socket.onclose = () => {
            const pill = document.getElementById("status-pill");
            pill.textContent = "RECONNECTING";
            pill.className = "status-pill";
            setTimeout(connectWebSocket, 3000);
        };

        socket.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                if (data.type === "speech") {
                    document.getElementById("live-subtitle").textContent = data.text;
                    pulseCore(0.8);
                } else if (data.type === "log") {
                    addLog(data.sender || "JARVIS", data.message);
                }
            } catch (e) {
                // Ignore raw text
            }
        };
    } catch (e) {
        console.error("WS connect error:", e);
    }
}

function pulseCore(scale) {
    const core = document.getElementById("plasma-center");
    if (core) {
        core.style.transform = `scale(${1.0 + scale * 0.4})`;
        setTimeout(() => {
            core.style.transform = "scale(1.0)";
        }, 300);
    }
}

function addLog(sender, text) {
    const box = document.getElementById("log-box");
    const div = document.createElement("div");
    const isUser = (sender.toLowerCase() === "user" || sender.toLowerCase() === "sir");
    div.className = "log-entry " + (isUser ? "log-user" : "log-jarvis");
    div.textContent = `[${sender.toUpperCase()}]: ${text}`;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
}

async function sendCommand(text) {
    if (!text) return;
    addLog("Sir", text);
    pulseCore(0.5);

    try {
        const resp = await fetch("/api/command", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ command: text })
        });
    } catch (e) {
        addLog("System", "Transmission failed: " + e.message);
    }
}

function submitInput() {
    const input = document.getElementById("cmd-input");
    const val = input.value.trim();
    if (val) {
        sendCommand(val);
        input.value = "";
    }
}

document.getElementById("cmd-input").addEventListener("keypress", (e) => {
    if (e.key === "Enter") submitInput();
});

// Periodic Telemetry Poll
async function pollTelemetry() {
    try {
        const resp = await fetch("/api/telemetry");
        if (resp.ok) {
            const data = await resp.json();
            document.getElementById("val-cpu").textContent = `${data.cpu_percent}%`;
            document.getElementById("val-ram").textContent = `${data.ram_percent}%`;
            document.getElementById("val-disk").textContent = `${data.disk_percent}%`;
            document.getElementById("val-gpu").textContent = `${data.gpu.load}%`;
        }
    } catch (e) {
        // Silent error
    }
}

setInterval(pollTelemetry, 2000);
pollTelemetry();
connectWebSocket();
