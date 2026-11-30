---
layout: default
title: Linux Based Multi Free Models Chat | Local AI Coding Console
description: A local-first Linux coding assistant that routes work across free NVIDIA Nemotron models and local GPT-OSS 20B with memory, tools, and file attachments.
keywords: local AI coding assistant, Linux AI, NVIDIA Nemotron, GPT-OSS 20B, multi-model chat, llama.cpp, MemT memory, developer tools
image: /assets/social-preview.png
author: ProperProperProper
---

<meta name="author" content="Linux Based Multi Free Models Chat contributors">
<meta name="robots" content="index, follow">
<meta property="og:type" content="website">
<meta property="og:title" content="Linux Based Multi Free Models Chat | Local AI Coding Console">
<meta property="og:description" content="Route coding and reasoning tasks across free Nemotron models and local GPT-OSS 20B on Linux.">
<meta property="og:url" content="https://properproperproper.github.io/linux-based-multi-free-models-chat/">
<meta property="og:image" content="/assets/social-preview.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Linux Based Multi Free Models Chat">
<meta name="twitter:description" content="A local-first multi-model coding console for Linux.">
<meta name="twitter:image" content="/assets/social-preview.png">
<link rel="canonical" href="https://properproperproper.github.io/linux-based-multi-free-models-chat/">

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "Linux Based Multi Free Models Chat",
  "applicationCategory": "DeveloperApplication",
  "operatingSystem": "Linux",
  "description": "A free local AI coding assistant and multi-model chat console for Linux using NVIDIA Nemotron, GPT-OSS 20B, memory, and developer tools.",
  "softwareHelp": {"@type": "CreativeWork", "url": "../README.md"}
}
</script>

# Linux Based Multi Free Models Chat

> A local-first coding console that routes work across free Nemotron models and local GPT-OSS 20B.

Linux Based Multi Free Models Chat is a Linux coding assistant for developers who want one console for model routing, local inference, persistent memory, and practical machine tools. It is intended to run on a standard openSUSE laptop with 16 GB RAM. It can use hosted free NVIDIA Nemotron models when configured, while keeping local GPT-OSS inference available through llama.cpp as an optional CPU workload.

## Why this project

The console is designed for real development work rather than simple chat. It shows route and progress information while a request is running, keeps conversation history, accepts files and code attachments, and can inspect or modify the local project when the user authorizes it.

## Highlights

- Automatic routing between free Nemotron chat models and local GPT-OSS 20B
- Specialist fallback support for harder coding and reasoning tasks
- GPT-OSS final response generation after specialist work
- MemT-style persistent local memory with semantic retrieval
- File attachments, chat history, model switching, token counts, and elapsed-time reporting
- Markdown responses with copyable code blocks
- Shell commands, visible terminal windows, sudo hand-off, file operations, process inspection, and machine specifications
- Optional GitHub connector and runtime credential settings
- Python orchestration with llama.cpp for local inference

## Request flow

```text
Question + optional files
          |
          v
   Request classifier/router
      |              |
      v              v
 Nemotron chat   GPT-OSS 20B
      |              |
      +-------> specialist tools/models
                         |
                         v
                 GPT-OSS final answer
```

The router selects only configured and operational models. Hosted credentials are optional when the local GPT-OSS service is available.

## Hardware baseline

A standard openSUSE laptop with 16 GB RAM is sufficient for the normal CPU-first setup. No NVIDIA GPU is required. Hosted Nemotron models handle the heavier inference when configured; local GPT-OSS 20B is optional and may respond more slowly on CPU.

## Quick start

```bash
cd "Linux Based Multi Free Models Chat"
./run.sh
```

The web console is normally available at `http://127.0.0.1:5000/`. Configure endpoint URLs and credentials through the application settings; never commit real keys, tokens, or passwords.

## Project layout

| Path | Purpose |
| --- | --- |
| `linux_based_multi_free_models_chat.py` | Flask app, routing, tools, history, and API endpoints |
| `cli.py` | Terminal client |
| `memory_adapter.py` | Persistent memory and retrieval integration |
| `transformer_specialists.py` | CPU Transformers specialist fallback |
| `web_templates/chat.html` | Browser console |
| `run.sh` | Local launcher and service startup helper |
| `memt-native-memory/` | MemT NativeMemory dependency/submodule |
| `README.md` | Full installation, configuration, and operations guide |

## Security

This project can execute local commands and edit files by design. Run it only on a trusted machine, keep it bound to localhost unless you understand the network implications, and store credentials in local settings or environment variables. The published repository must contain placeholders only.

## Documentation

See the [full README](../README.md) for installation, model configuration, systemd services, troubleshooting, and development notes.

## License

Add the license you intend to use before publishing this repository.
