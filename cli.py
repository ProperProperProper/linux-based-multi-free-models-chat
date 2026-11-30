#!/usr/bin/env python3
"""Linux Based Multi Free Models Chat command-line client.

A minimal interactive CLI that discovers *all free NVIDIA AI Studio models* via the
OpenAI‑compatible endpoint and then runs a chat REPL similar to the original
Codex CLI.

Prerequisites
--------------
* A virtual environment with the ``openai`` package installed (``~/ai-tools-venv``).
* NVIDIA API key stored in ``~/.ngc_api_key``.
* Environment variables set – the script will set them automatically if they are
  missing, but you can also export them manually:

  export OPENAI_API_KEY=$(cat ~/.ngc_api_key)
  export OPENAI_BASE_URL="https://integrate.api.nvidia.com/v1"

Usage
-----
$ cd "$HOME/PROJECTS/Linux Based Multi Free Models Chat"
$ source ~/ai-tools-venv/bin/activate
$ python cli.py

You will be presented with a numbered list of models, pick one, then type your
messages. Type ``exit`` or press ``Ctrl‑D`` to quit.
"""

import os
import sys
from typing import List

try:
    from openai import OpenAI
except ImportError:
    sys.stderr.write("Error: openai package not installed. Activate the venv first.\n")
    sys.exit(1)

# ---------------------------------------------------------------------------
# Ensure required environment variables are present.
# ---------------------------------------------------------------------------
API_KEY = os.getenv("OPENAI_API_KEY") or os.getenv("NVIDIA_API_KEY")
if not API_KEY:
    # Try to read from the default key file
    key_path = os.path.expanduser("~/.ngc_api_key")
    if os.path.isfile(key_path):
        with open(key_path) as f:
            API_KEY = f.read().strip()
    else:
        sys.stderr.write("Error: NVIDIA API key not found. Set OPENAI_API_KEY or place it in ~/.ngc_api_key\n")
        sys.exit(1)

BASE_URL = os.getenv("OPENAI_BASE_URL", "https://integrate.api.nvidia.com/v1")

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

# ---------------------------------------------------------------------------
# Helper: fetch the list of models from the endpoint.
# ---------------------------------------------------------------------------
def fetch_models() -> List[str]:
    try:
        resp = client.models.list()
        return [m.id for m in resp.data]
    except Exception as e:
        sys.stderr.write(f"Failed to retrieve model list: {e}\n")
        sys.exit(1)

# ---------------------------------------------------------------------------
# Interactive menu to pick a model.
# ---------------------------------------------------------------------------
def pick_model(models: List[str]) -> str:
    print("Available NVIDIA AI Studio models (free tier):")
    for idx, name in enumerate(models, start=1):
        print(f"{idx}) {name}")
    while True:
        choice = input("Select a model (number): ")
        if not choice.isdigit():
            print("Please enter a numeric choice.")
            continue
        idx = int(choice)
        if 1 <= idx <= len(models):
            return models[idx - 1]
        else:
            print("Choice out of range – try again.")

# ---------------------------------------------------------------------------
# Simple REPL chat loop.
# ---------------------------------------------------------------------------
def chat_loop(selected_model: str):
    print(f"\nChatting with model: {selected_model}\nType 'exit' or press Ctrl‑D to quit.\n")
    while True:
        try:
            user_msg = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if user_msg.strip().lower() in {"exit", "quit"}:
            print("\nGoodbye!")
            break
        try:
            resp = client.chat.completions.create(
                model=selected_model,
                messages=[{"role": "user", "content": user_msg}],
                temperature=0.2,
                max_tokens=512,
            )
            answer = resp.choices[0].message.content
            print(f"Assistant: {answer}\n")
        except Exception as e:
            sys.stderr.write(f"Error during request: {e}\n")
            # Continue the loop – the user may want to try again.

def main():
    models = fetch_models()
    if not models:
        sys.stderr.write("No models returned from the endpoint.\n")
        sys.exit(1)
    model = pick_model(models)
    chat_loop(model)

if __name__ == "__main__":
    main()
