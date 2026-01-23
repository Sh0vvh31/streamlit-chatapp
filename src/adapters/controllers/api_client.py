# api_client.py
"""Thin wrapper around the LLM REST endpoint."""
from __future__ import annotations

import json
import logging
from typing import Any, Dict, Optional

import requests
from config import API_URL, LOG_API_CALLS

import os
import time


# ── Logging setup ─────────────────────────────────────
# Create a module‑level logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)          # <‑‑  DEBUG level for full trace

# StreamHandler that writes to the console
stream_handler = logging.StreamHandler()
stream_handler.setLevel(logging.DEBUG)
stream_handler.setFormatter(
    logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
)
logger.addHandler(stream_handler)

# ── Helper for debug buffer (optional) ─────────────────────
debug_buffer = []      # holds the last 100 debug messages


def _debug(msg: str) -> None:
    """Append a message to the debug buffer & log it."""
    logger.debug(msg)
    debug_buffer.append(msg)
    # keep only the last 100 lines
    if len(debug_buffer) > 100:
        debug_buffer.pop(0)

def send_message(
    message: str,
    *,
    model: str,
    conversation_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Send a user message to the Ollama chat endpoint and return a *single* response string.

    Parameters
    ----------
    message : str
        The user prompt.
    model : str
        Ollama model name (e.g. "gpt-oss:20b").
    conversation_id : str | None, optional
        Optional conversation ID for multi‑turn sessions.

    Returns
    -------
    dict
        ``{"response": <assistant text>, "conversation_id": <id>}``
    """
    # … prepare data …
    _debug(f"Sending request to {model} with {len(message)} messages")

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": message}],
    }

    if conversation_id:
        payload["conversation_id"] = conversation_id

    if LOG_API_CALLS:
        logger.debug(f"POST {API_URL} payload={json.dumps(payload)}")

    # 1️⃣  Ask the API *with streaming enabled*
    resp = requests.post(API_URL, json=payload, stream=True)
    resp.raise_for_status()

    # 2️⃣  Accumulate tokens that come back one per line
    full_text = ""
    conv_id: Optional[str] = conversation_id

    for raw_line in resp.iter_lines(decode_unicode=True):
        # ``raw_line`` is a *bytes* object when ``decode_unicode=False``.
        # When ``decode_unicode=True`` it is already a str.
        if not raw_line:  # skip empty lines that the server may send
            continue

        try:
            chunk = json.loads(raw_line)
            _debug(f"Received token: {chunk!r}")
        except json.JSONDecodeError:
            logger.warning("Could not parse line: %s", raw_line)
            continue

        # Each chunk looks like:
        # {
        #   "model": "...",
        #   "created_at": "...",
        #   "message": {"role":"assistant","content":"some token"},
        #   "conversation_id": "some-id"   # optional
        # }
        msg = chunk.get("message", {})
        content = msg.get("content", "")

        # Only accept string tokens
        if isinstance(content, str) and content:
            full_text += content

        # Capture conversation_id the first time it appears
        if conv_id is None and "conversation_id" in chunk:
            conv_id = chunk["conversation_id"]

    # 3️⃣  Wrap the result for the UI
    result = {"response": full_text.strip(), "conversation_id": conv_id}

    if LOG_API_CALLS:
        logger.debug(f"Response: {json.dumps(result)}")

    # We do **not** call ``resp.json()`` here – the body was already streamed.
    return result
