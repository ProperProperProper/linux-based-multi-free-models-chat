# Linux Based Multi Free Models Chat

> A free, local-first Linux AI coding assistant with automatic multi-model routing, Nemotron, GPT-OSS 20B, memory, and developer tools.

[![Linux](https://img.shields.io/badge/platform-openSUSE%20%7C%20Linux-35a854?logo=linux&logoColor=white)](https://www.opensuse.org/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab?logo=python&logoColor=white)](https://www.python.org/)
[![Rust memory](https://img.shields.io/badge/MemT%20memory-PyTorch-ee4c2c?logo=pytorch&logoColor=white)](memt-native-memory/)
[![Free models](https://img.shields.io/badge/models-free%20Nemotron%20%2B%20local%20GPT--OSS-8a2be2)](#models-and-routing)

Project landing page: [docs/index.md](docs/index.md) (GitHub Pages-ready).

Linux Based Multi Free Models Chat is a **local AI coding assistant**, **multi-model chat console**, and **developer automation tool** for Linux. It combines free NVIDIA Nemotron chat models with optional local GPT-OSS 20B inference, persistent memory, file attachments, GitHub access, and controlled terminal/file tools. It is designed for a standard openSUSE laptop with 16 GB RAM and does not require an NVIDIA GPU.

The Python console routes routine questions, coding tasks, and harder reasoning requests to the most suitable available model. It keeps the user informed with visible progress, route selection, elapsed time, and token usage.

![Linux Based Multi Free Models Chat portal](docs/assets/portal-screenshot.png)

*Portal screenshot showing model selection, chat history, progress, token usage, file attachment, and coding shortcuts.*

## Why use it

- **One coding workspace:** chat, files, terminal commands, machine inspection, and GitHub operations in one console.
- **Free-first routing:** use available Nemotron models or fall back to local GPT-OSS instead of requiring a paid API.
- **Local and private by design:** memory, attachments, and local-model inference stay on the machine unless you choose a hosted endpoint.
- **Laptop-friendly:** CPU-first defaults work on openSUSE with 16 GB RAM.

## Table of contents

- [Features](#features)
- [Architecture](#architecture)
- [Requirements](#requirements)
- [Installation](#installation)
- [Models and routing](#model-routing)
- [Persistent memory](#persistent-memory)
- [Running the web console](#running-the-web-console)
- [Troubleshooting](#troubleshooting)
- [Security](#security-and-publication-checklist)

## Features

- Web console designed for coding tasks
- Free NVIDIA Nemotron model discovery and routing
- Local GPT-OSS 20B inference through llama.cpp
- Automatic routing for routine and difficult requests
- Optional Nemotron specialist routing with GPT-OSS finalization
- Persistent chat history in the browser
- Persistent MemT-style local memory
- CPU Transformers embeddings and semantic reranking
- File and code attachments
- Markdown-style responses with copyable code blocks
- Token usage and elapsed-time reporting
- Visible model-route reporting
- Shell command execution
- File read and write tools
- Interactive terminal windows for commands requiring a TTY
- Sudo commands routed to a visible terminal
- Machine specification and process inspection tools
- GitHub API connector
- Runtime settings page for NVIDIA and GitHub credentials
- systemd user services for automatic startup

## Architecture

```text
Browser console
      |
      v
Flask orchestration service
      |
      +-- Automatic model router
      |      +-- NVIDIA Nemotron chat models
      |      +-- Local GPT-OSS 20B
      |      +-- Specialist fallback handling
      |
      +-- Local memory pipeline
      |      +-- MemT-style NativeMemoryBlock
      |      +-- Transformers embeddings
      |      +-- Semantic reranking
      |
      +-- Coding tools
      |      +-- Shell commands
      |      +-- File reads and writes
      |      +-- Interactive terminal windows
      |      +-- Machine inspection
      |      +-- GitHub API
      |
      +-- llama.cpp OpenAI-compatible server
             +-- GPT-OSS 20B GGUF model
```

The hosted NVIDIA API is used only for models that are available through the configured OpenAI-compatible endpoint. The local GPT-OSS server runs independently through llama.cpp.

## Requirements

### Practical baseline

- openSUSE Linux (other modern Linux distributions should also work)
- Standard laptop with 16 GB RAM
- Python 3.11 or newer
- A working graphical terminal emulator such as `xterm`, `gnome-terminal`, or `konsole`
- `systemd --user` for automatic service startup
- Sufficient storage for any optional local model files

An NVIDIA GPU is not required. The normal configuration uses hosted free Nemotron models and CPU-based tools. Local GPT-OSS inference is optional and can be slower on a laptop; reduce context/output limits when needed. NVIDIA NIM containers are optional and require separate NVIDIA hardware and container tooling.

### Python packages

The application uses:

- Flask
- OpenAI-compatible Python client
- PyTorch
- Transformers
- sentence-transformers
- The vendored `memt-native-memory` implementation

## Project layout

```text
Linux Based Multi Free Models Chat/
├── linux_based_multi_free_models_chat.py  # Flask application and orchestration
├── transformer_specialists.py             # CPU Transformers embedding and reranking
├── memory_adapter.py                      # Persistent MemT-style memory adapter
├── cli.py                                 # Terminal chat client
├── run.sh                                 # Web console launcher
├── web_templates/
│   └── chat.html                          # Coding-focused web console
├── memt-native-memory/                    # Vendored MemT-style PyTorch reference
├── memory_store.json                      # Local persistent memory records
└── README.md
```

Generated Python caches are not part of the source project and should not be committed.

## Installation

Create or activate a Python environment, then install the dependencies.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install flask openai torch transformers sentence-transformers
```

The project already contains the `memt-native-memory` source under `memt-native-memory/`. No external package installation is required for that component.

## NVIDIA API configuration

The application accepts an NVIDIA credential from any of these environment variables:

```bash
export NVIDIA_API_KEY="<NVIDIA_API_KEY>"
export NGC_API_KEY="<NVIDIA_API_KEY>"
```

The default hosted endpoint is:

```bash
export NVIDIA_BASE_URL="https://integrate.api.nvidia.com/v1"
```

The application also checks the following local file when present:

```text
<USER_HOME>/.ngc_api_key
```

Never commit an API key, token, credential file, or private environment file to GitHub. Use placeholders such as `<NVIDIA_API_KEY>` in documentation and deployment examples.

If no NVIDIA key is detected, open the settings page and enter one for the running session:

```text
http://127.0.0.1:5000/settings
```

## Running the web console

```bash
cd "<PROJECT_ROOT>/Linux Based Multi Free Models Chat"
source "<VIRTUAL_ENV>/bin/activate"
./run.sh
```

The console listens on:

```text
http://127.0.0.1:5000/
```

The application binds to all interfaces by default. Restrict the bind address or place the service behind an authenticated reverse proxy before exposing it beyond a trusted network.

## Local GPT-OSS 20B

The project supports a local GPT-OSS 20B GGUF model through llama.cpp. The local server must expose an OpenAI-compatible API at:

```text
http://127.0.0.1:8081/v1
```

The model alias must be:

```text
gpt-oss-20b
```

The project can use any compatible llama.cpp launcher. A typical command is:

```bash
<LLAMA_SERVER_BIN> \
  -m "<MODEL_DIR>/gpt-oss-20b-MXFP4.gguf" \
  --alias gpt-oss-20b \
  --jinja \
  -c 4096 \
  --host 127.0.0.1 \
  --port 8081
```

Override the local endpoint when needed:

```bash
export GPT_OSS_BASE_URL="http://127.0.0.1:8081/v1"
```

The web console adds GPT-OSS to the selector only when the local endpoint responds to `/v1/models`.

## Model routing

The model selector provides an `auto` route and direct model selection.

Automatic routing uses a lightweight request classifier:

- Routine prompts prefer Nemotron Lightning.
- Coding, debugging, architecture, research, analysis, and long multi-step prompts prefer stronger Nemotron candidates.
- Local GPT-OSS is included as a fallback and can finalize specialist output.
- If a selected endpoint fails, the router tries the next available candidate.

The response includes the model route in the console and in the JSON response as `model_used`.

Only the configured free Nemotron allowlist is exposed as final chat models. Non-chat models cannot produce the final answer and are treated as specialist candidates only when their correct endpoint is available.

## Persistent memory

The memory pipeline combines three layers:

1. `NativeMemoryBlock` from the vendored MemT-style PyTorch reference.
2. A persistent local record store in `memory_store.json`.
3. A CPU Transformers encoder using `sentence-transformers/all-MiniLM-L6-v2` for semantic reranking.

The first run downloads the embedding model from Hugging Face. After the model is cached, the application loads it with `local_files_only=True` and does not contact Hugging Face for metadata.

Memory is currently shared across chats and models. Remove `memory_store.json` to reset the persistent memory store.

The MemT component is used as a local memory sidecar. Hosted NVIDIA APIs do not expose transformer hidden states, so the project does not claim direct hidden-state integration into Nemotron layers.

## File attachments

The console accepts multiple attachments per message.

- UTF-8 text and source files are included in the prompt.
- Text content is capped per file before being sent to the model.
- Binary files are represented by file name and size metadata.
- Uploaded files are processed in memory and are not automatically stored as permanent files.

Avoid attaching secrets, private keys, tokens, or confidential documents unless the deployment is trusted.

## Coding tools

The agent can use these tools through model tool calls:

- `shell` runs non-interactive commands.
- `open_terminal` opens a visible terminal window for interactive commands.
- Commands containing `sudo` are routed to the visible terminal so the user can enter the password there.
- `read_file` reads UTF-8 files.
- `write_file` writes files and creates parent directories.
- `machine_specs` reports OS, CPU, memory, disks, and NVIDIA GPU information.
- `machine_processes` reports active processes and resource usage.

These tools have broad local permissions. Run the console only in an environment where the selected model and user prompts are trusted.

## GitHub connector

Open the settings page and enter a GitHub personal access token for the running session:

```text
http://127.0.0.1:5000/settings
```

The connector endpoint is:

```http
POST /github
Content-Type: application/json
```

Example request:

```bash
curl -X POST http://127.0.0.1:5000/github \
  -H 'Content-Type: application/json' \
  -d '{"endpoint":"/user/repos"}'
```

The endpoint accepts GitHub REST API paths such as:

- `/user`
- `/user/repos`
- `/repos/<OWNER>/<REPOSITORY>`
- `/repos/<OWNER>/<REPOSITORY>/issues`

Use a GitHub token with the smallest scopes needed for the intended work. Do not commit the token or store it in the repository.

## Settings page

The settings page accepts runtime credentials without placing them in source files:

- NVIDIA API key
- GitHub token

These values are loaded into the running process. Restarting the service clears runtime-entered values unless the application is configured with environment variables or a local credential file.

## systemd user services

The web console service is:

```text
linux-based-multi-free-models-chat.service
```

The local model service is:

```text
gpt-oss-20b.service
```

Useful commands:

```bash
systemctl --user daemon-reload
systemctl --user enable linux-based-multi-free-models-chat.service
systemctl --user start linux-based-multi-free-models-chat.service
systemctl --user status linux-based-multi-free-models-chat.service
systemctl --user status gpt-oss-20b.service
journalctl --user -u linux-based-multi-free-models-chat.service -f
journalctl --user -u gpt-oss-20b.service -f
```

The service path contains spaces and must remain escaped correctly in the systemd unit file.

## Troubleshooting

### No models appear

Check the NVIDIA API key and endpoint:

```bash
curl -H "Authorization: Bearer <NVIDIA_API_KEY>" \
  "https://integrate.api.nvidia.com/v1/models"
```

Then restart the gateway.

### GPT-OSS does not appear

Check the local server:

```bash
curl http://127.0.0.1:8081/v1/models
systemctl --user status gpt-oss-20b.service
```

### The local model is slow

GPT-OSS 20B is running on CPU in the default configuration. Reduce context and output limits or use Nemotron Lightning for shorter requests.

### Memory model loading fails

Confirm the virtual environment contains PyTorch, Transformers, and sentence-transformers:

```bash
python -c "import torch, transformers, sentence_transformers; print('ok')"
```

The application falls back to its deterministic memory representation if the Transformers specialist cannot load.

### GitHub returns 401

Open `/settings`, enter a valid GitHub token, and retry. The token must have the scopes required by the repository operations being requested.

### The portal returns 404 for a model

The model may be listed in a catalog but unavailable for the selected inference API. Choose another chat model. Embeddings, reranking, and guardrail models require their own service schemas and endpoints.

## Security and publication checklist

Before publishing this project:

- Remove `.env` files and local credential files.
- Confirm no API keys or GitHub tokens exist in Git history.
- Add local memory stores to `.gitignore` if they may contain sensitive prompts.
- Add generated `__pycache__` directories to `.gitignore`.
- Replace private paths with placeholders in documentation.
- Review broad shell and file permissions before exposing the service to a network.
- Use a reverse proxy with authentication for remote access.

## License

The application code can be distributed under the license chosen for this project. The vendored `memt-native-memory` implementation retains its Apache-2.0 license and attribution. Review the licenses of downloaded model weights and third-party dependencies before redistribution.
