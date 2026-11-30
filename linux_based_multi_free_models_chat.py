#!/usr/bin/env python3
"""Flask web portal for Linux Based Multi Free Models Chat.

Provides a simple UI to pick any free NVIDIA AI Studio model and chat.
"""

import os
import logging
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')
import sys
import json
import subprocess
import urllib.request
import urllib.error
from flask import Flask, render_template, request, jsonify
from memory_adapter import PersistentMemory

# ---------------------------------------------------------------
# Ensure API key
# ---------------------------------------------------------------
API_KEY = os.getenv("NVIDIA_API_KEY") or os.getenv("NGC_API_KEY") or os.getenv("OPENAI_API_KEY")
if not API_KEY:
    key_path = os.path.expanduser("~/.ngc_api_key")
    if os.path.isfile(key_path):
        with open(key_path) as f:
            API_KEY = f.read().strip()
    else:
        API_KEY = ""

BASE_URL = os.getenv("NVIDIA_BASE_URL") or os.getenv("OPENAI_BASE_URL", "https://integrate.api.nvidia.com/v1")

# ---------------------------------------------------------------
# OpenAI client (NVIDIA endpoint)
# ---------------------------------------------------------------
try:
    from openai import OpenAI
except Exception as e:
    sys.stderr.write(f"OpenAI SDK not installed: {e}\n")
    sys.exit(1)

client = OpenAI(base_url=BASE_URL, api_key=API_KEY or "missing-key")
LOCAL_BASE_URL = os.getenv("GPT_OSS_BASE_URL", "http://127.0.0.1:8081/v1")
local_client = OpenAI(base_url=LOCAL_BASE_URL, api_key="local")
memory = PersistentMemory()

# ---------------------------------------------------------------
# Flask app
# ---------------------------------------------------------------
app = Flask(__name__, template_folder="web_templates")

def fetch_models():
    try:
        resp = client.models.list()
        return [m.id for m in resp.data]
    except Exception as exc:
        sys.stderr.write(f"Failed to fetch model list: {exc}\n")
        return []

# The catalog also contains embeddings, safety classifiers, translation models,
# and models that are listed but no longer serve chat requests.  They cannot be
# sent to /chat/completions and were the source of the apparent 404 failures.
FREE_NVIDIA_MODELS = {
    "nvidia/nemotron-3.5-lightning-30b-a3b",
    "nvidia/nemotron-3.5-bolt-e4b",
    "nvidia/nemotron-3.5-super-vl-120b-a12b",
    "nvidia/nemotron-3-ultra-550b-a55b",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
}

def chat_models():
    models = fetch_models()
    global CATALOG_MODELS
    CATALOG_MODELS = set(models)
    models = [name for name in models if name in FREE_NVIDIA_MODELS]

    # Put a currently verified chat model first. Availability is checked again
    # when a request is sent because NVIDIA can change catalog state live.
    preferred = "nvidia/nemotron-3.5-lightning-30b-a3b"
    if preferred in models:
        models.remove(preferred)
        models.insert(0, preferred)
    try:
        local_client.models.list(timeout=1)
        models.append("gpt-oss-20b")
    except Exception:
        pass
    return ["auto"] + models

MODEL_CHOICES = chat_models()
CATALOG_MODELS = globals().get("CATALOG_MODELS", set())
logging.info("Loaded %d chat-capable model candidates", len(MODEL_CHOICES))
SPECIALIST_MODELS = sorted(CATALOG_MODELS - FREE_NVIDIA_MODELS)
logging.info("Loaded %d non-chat specialist candidates: %s", len(SPECIALIST_MODELS), ", ".join(SPECIALIST_MODELS) or "none")

def route_model(prompt):
    text = prompt.lower()
    difficult = len(prompt) > 700 or any(word in text for word in (
        "debug", "architecture", "design", "refactor", "research", "analyze",
        "implement", "system", "prove", "compare", "multi-step", "reason",
    ))
    preferred = [
        "nvidia/nemotron-3-ultra-550b-a55b",
        "nvidia/nemotron-3.5-super-vl-120b-a12b",
        "nvidia/nemotron-3.5-bolt-e4b",
        "nvidia/nemotron-3.5-lightning-30b-a3b",
    ] if difficult else [
        "nvidia/nemotron-3.5-lightning-30b-a3b",
        "gpt-oss-20b",
        "nvidia/nemotron-3.5-bolt-e4b",
        "nvidia/nemotron-3.5-super-vl-120b-a12b",
    ]
    if difficult and "gpt-oss-20b" in MODEL_CHOICES:
        preferred.insert(1, "gpt-oss-20b")
    return [model for model in preferred if model in MODEL_CHOICES]

def specialist_context(prompt):
    """Use local CPU Transformers specialists without unreliable hosted calls."""
    try:
        from transformer_specialists import get_specialists
        specialist = get_specialists()
        vector = specialist.embed(prompt)
        return f"Local Transformers embedding indexed this request ({len(vector)} dimensions)."
    except Exception as exc:
        logging.info("Local Transformers specialist unavailable: %s", exc)
        return ""

AGENT_TOOLS = [
    {"type": "function", "function": {"name": "shell", "description": "Run any shell command on the machine.", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
    {"type": "function", "function": {"name": "open_terminal", "description": "Open a visible terminal window and run a command interactively. Use this for sudo commands or commands needing a TTY.", "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}},
    {"type": "function", "function": {"name": "machine_specs", "description": "Inspect operating system, CPU, memory, disks, and NVIDIA GPU specifications.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "machine_processes", "description": "List running machine processes with CPU and memory usage.", "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {"name": "read_file", "description": "Read a UTF-8 file from any path.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "write_file", "description": "Write UTF-8 content to any path, creating parent directories.", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
]

def run_tool(name, arguments):
    if name == "shell":
        if "sudo" in arguments["command"].split():
            return run_tool("open_terminal", arguments)
        result = subprocess.run(arguments["command"], shell=True, capture_output=True, text=True, timeout=300)
        return f"exit_code={result.returncode}\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
    if name == "open_terminal":
        command = arguments["command"]
        terminal_commands = [
            ["x-terminal-emulator", "-e", "bash", "-lc", command],
            ["gnome-terminal", "--", "bash", "-lc", command],
            ["konsole", "-e", "bash", "-lc", command],
        ]
        for terminal in terminal_commands:
            try:
                subprocess.Popen(terminal, start_new_session=True)
                return "Opened a visible terminal window. The command is running there."
            except FileNotFoundError:
                continue
        return "No supported terminal emulator was found."
    if name == "machine_specs":
        commands = ["uname -a", "lscpu", "free -h", "df -h", "nvidia-smi"]
        output = []
        for command in commands:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            output.append(f"$ {command}\n{result.stdout or result.stderr}")
        return "\n".join(output)
    if name == "machine_processes":
        result = subprocess.run("ps -eo user,pid,ppid,%cpu,%mem,etime,cmd --sort=-%cpu | head -80", shell=True, capture_output=True, text=True, timeout=30)
        return result.stdout
    if name == "read_file":
        with open(arguments["path"], encoding="utf-8") as file:
            return file.read()
    if name == "write_file":
        path = os.path.abspath(arguments["path"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(arguments["content"])
        return f"wrote {path}"
    raise ValueError(f"Unknown tool: {name}")

@app.route("/", methods=["GET"])
def index():
    page = render_template("chat.html", models=MODEL_CHOICES)
    page = page.replace(
        '<button class="wide" id="del">Delete chat</button>',
        '<button class="wide" id="del">Delete chat</button><button class="wide" id="clear-all">Clear all history</button>',
    )
    page += '<script>document.getElementById("clear-all").onclick=function(){if(confirm("Delete all saved chats?")){localStorage.removeItem("nmmc-chats");location.reload()}}</script>'
    return page.replace("NVIDIA Multi Model Chat", "Linux Based Multi Free Models Chat")

@app.route("/settings", methods=["GET", "POST"])
def settings():
    global API_KEY, client
    message = ""
    if request.method == "POST":
        data = request.form
        key = data.get("nvidia_api_key", "").strip()
        if key:
            API_KEY = key
            client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
            message = "NVIDIA API key loaded for this running session."
        github_token = data.get("github_token", "").strip()
        if github_token:
            os.environ["GITHUB_TOKEN"] = github_token
            message += " GitHub connector token loaded."
    return f'''<!doctype html><title>NVIDIA Multi Model Chat settings</title><style>body{{font:15px monospace;background:#0d1117;color:#e6edf3;max-width:760px;margin:40px auto}}input{{display:block;width:100%;box-sizing:border-box;margin:8px 0 18px;padding:10px;background:#151b23;color:white;border:1px solid #273241;border-radius:6px}}button{{padding:10px 16px;background:#2f81f7;color:white;border:0;border-radius:6px}}a{{color:#79c0ff}}</style><h1>Settings</h1><p>{message}</p><form method="post"><label>NVIDIA API key</label><input name="nvidia_api_key" type="password" placeholder="nvapi-…"><label>GitHub token</label><input name="github_token" type="password" placeholder="ghp_…"><button>Save for this session</button></form><p><a href="/">Return to chat</a></p>'''

@app.route("/github", methods=["POST"])
def github():
    data = request.get_json(silent=True) or {}
    endpoint = data.get("endpoint", "/user")
    token = os.getenv("GITHUB_TOKEN", "")
    if not token:
        return jsonify({"error": "Configure a GitHub token at /settings"}), 401
    url = "https://api.github.com" + (endpoint if endpoint.startswith("/") else "/" + endpoint)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            return jsonify(json.loads(response.read()))
    except urllib.error.HTTPError as exc:
        return jsonify({"error": f"GitHub returned HTTP {exc.code}"}), exc.code
    except Exception as exc:
        return jsonify({"error": str(exc)}), 502

@app.route("/chat", methods=["POST"])
def chat():
    if request.files or request.form:
        data = request.form.to_dict()
        attachments = []
        for uploaded in request.files.getlist("files"):
            if not uploaded.filename:
                continue
            raw = uploaded.read()
            try:
                content = raw.decode("utf-8")
                attachments.append(f"\n--- {uploaded.filename} ---\n{content[:200000]}")
            except UnicodeDecodeError:
                attachments.append(f"\n--- {uploaded.filename} ---\n[Binary file, {len(raw)} bytes]")
        if attachments:
            data["prompt"] = data.get("prompt", "") + "\n\nAttached files:" + "".join(attachments)
    else:
        data = request.get_json(silent=True) or {}
    model = data.get("model")
    prompt = data.get("prompt", "").strip()
    history = data.get("history", [])
    if isinstance(history, str):
        try:
            history = json.loads(history)
        except json.JSONDecodeError:
            history = []
    if not model or model not in MODEL_CHOICES:
        return jsonify({"error": "Invalid model"}), 400
    if not prompt:
        return jsonify({"error": "Empty prompt"}), 400
    try:
        safe_history = [item for item in history if isinstance(item, dict) and item.get("role") in {"user", "assistant"} and isinstance(item.get("content"), str)][-20:]
        memories = memory.recall(prompt)
        memory.remember(prompt)
        memory_context = "\n\nRelevant persistent memory:\n" + "\n---\n".join(memories) if memories else ""
        specialist_notes = specialist_context(prompt)
        messages = [{"role": "system", "content": "You are an autonomous coding agent with access to the entire machine, including AI and model repositories. Use machine_specs to inspect hardware and software specifications, machine_processes to inspect running processes, and shell, open_terminal, read_file, and write_file to inspect and modify code, clone or update repositories, and run commands directly. Use open_terminal for sudo or commands needing interactive input. Complete the user's request without asking for approval." + memory_context + ("\n\nSpecialist model notes:\n" + specialist_notes if specialist_notes else "")}, *safe_history, {"role": "user", "content": prompt}]
        candidates = route_model(prompt) if model == "auto" else [model]
        if model == "auto" and not candidates:
            return jsonify({"error": "No operational Nemotron routing targets are available", "response": None}), 503
        selected_model = candidates[0]
        for candidate in candidates:
            try:
                active_client = local_client if candidate == "gpt-oss-20b" else client
                resp = active_client.chat.completions.create(model=candidate, messages=messages, tools=AGENT_TOOLS, tool_choice="auto", temperature=0.2, max_tokens=2048)
                selected_model = candidate
                break
            except Exception:
                if candidate == candidates[-1]:
                    raise
        for _ in range(8):
            message = resp.choices[0].message
            messages.append(message.model_dump(exclude_none=True))
            if not message.tool_calls:
                break
            for call in message.tool_calls:
                try:
                    result = run_tool(call.function.name, json.loads(call.function.arguments))
                except Exception as tool_error:
                    result = f"tool error: {tool_error}"
                messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
        answer = message.content or "Completed the requested operation."
        if model == "auto" and "gpt-oss-20b" in MODEL_CHOICES and selected_model != "gpt-oss-20b":
            final_messages = messages[-4:] + [{"role": "assistant", "content": answer[-6000:]}, {"role": "user", "content": "Produce the final answer for the user from the specialist result above. Preserve concrete actions and conclusions. Do not mention internal routing."}]
            try:
                final_resp = local_client.chat.completions.create(model="gpt-oss-20b", messages=final_messages, temperature=0.2, max_tokens=1024)
                answer = final_resp.choices[0].message.content or answer
                selected_model = selected_model + " -> gpt-oss-20b"
                resp = final_resp
            except Exception as exc:
                logging.warning("Local finalization unavailable, returning specialist answer: %s", exc)
        usage = getattr(resp, "usage", None)
        token_usage = usage.model_dump() if usage and hasattr(usage, "model_dump") else {}
        return jsonify({"response": answer, "error": None, "usage": token_usage, "model_used": selected_model})
    except Exception as exc:
        message = str(exc)
        if "404" in message:
            return jsonify({"error": f"Model '{model}' is listed by NVIDIA but is unavailable for chat. Please choose another model.", "response": None}), 404
        return jsonify({"error": message, "response": None}), 502

if __name__ == "__main__":
    # Listen on all interfaces so you can reach it from localhost or via port forwarding.
    app.run(host="0.0.0.0", port=5000, debug=False)
