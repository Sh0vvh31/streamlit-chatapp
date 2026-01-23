# config.py
"""Centralised configuration (read from environment)."""

import os

# Host + port of the LLM service (default to localhost:8000)
API_HOST: str = os.getenv("API_HOST", "192.168.0.29")
API_PORT: str = os.getenv("API_PORT", "11434")

# Build the full URL once – all requests will hit this endpoint
API_URL: str = f"http://{API_HOST}:{API_PORT}/api/chat"

# Optional: log all requests to the console (helpful while debugging)
LOG_API_CALLS: bool = os.getenv("LOG_API_CALLS", "false").lower() in ("1", "true", "yes")
