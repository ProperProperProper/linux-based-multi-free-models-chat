#!/usr/bin/env bash
# Quick launcher for the web portal.

# Activate the virtual environment
source "$HOME/ai-tools-venv/bin/activate"

# Ensure API key and base URL are exported
export NVIDIA_API_KEY=$(cat "$HOME/.ngc_api_key")
export NGC_API_KEY="$NVIDIA_API_KEY"
export NVIDIA_BASE_URL="https://integrate.api.nvidia.com/v1"

# Run Flask app
python "$HOME/PROJECTS/Linux Based Multi Free Models Chat/linux_based_multi_free_models_chat.py"
