"""Day 1 smoke test — prove the stack end-to-end.

What this script does:
  1. Loads your `.env` (optional on Day 1; Ollama needs no key).
  2. Sends a single soccer question to Qwen 2.5 14B running locally via Ollama.
  3. Routes through LiteLLM — the same library we'll use for DeepSeek and
     Anthropic later. Today it only talks to Ollama, but the code stays
     identical when we flip providers in Week 4.
  4. Prints the answer, timing, and token counts.

If this works, your local agentic stack is alive. Day 2 adds real tools.

Run:
    uv run python scripts/01_hello_world.py
"""
from __future__ import annotations

import os
import sys
import time

from dotenv import load_dotenv

# Load .env if it exists. Day 1 doesn't need any keys, so no error if missing.
load_dotenv()

# LiteLLM emits a lot of info logs by default. Quiet it for a clean Day 1 output.
os.environ.setdefault("LITELLM_LOG", "WARNING")

try:
    import litellm
except ImportError:
    print("ERROR: litellm is not installed.")
    print("Did you run `uv sync` in the worldcup-forecaster folder? Try it again.")
    sys.exit(1)


# --- Config ---------------------------------------------------------------

# Model string format for LiteLLM + Ollama is `ollama/<tag-from-`ollama list`>`.
# If you pulled a different quantization, change this string to match.
MODEL = "ollama/qwen2.5:14b-instruct-q8_0"

# Where your local Ollama is listening. Default is 11434.
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

SYSTEM_PROMPT = (
    "You are a concise soccer analyst. Keep answers under 80 words. "
    "Use plain language, no hype, no emoji."
)

USER_QUESTION = (
    "The UEFA Champions League 2025/26 semifinals kick off on April 28. "
    "What are the three most predictive factors for a knockout tie at that stage? "
    "Rank them from most to least important."
)


# --- Run ------------------------------------------------------------------

def main() -> int:
    print(f"Model:     {MODEL}")
    print(f"Ollama at: {OLLAMA_BASE_URL}")
    print(f"Asking {MODEL}...")
    print()

    start = time.perf_counter()
    try:
        response = litellm.completion(
            model=MODEL,
            api_base=OLLAMA_BASE_URL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": USER_QUESTION},
            ],
            temperature=0.3,
            # A hard ceiling in case the model starts rambling. Qwen 2.5 respects
            # the system instruction well, so this should rarely fire.
            max_tokens=400,
        )
    except Exception as e:
        return handle_error(e)

    elapsed = time.perf_counter() - start
    print(response)

    # LiteLLM normalizes responses to the OpenAI chat-completion shape,
    # regardless of which provider answered.
    model_name = response.model
    tools_called = getattr(response, "tools_called", None) or []
    content = response.choices[0].message.content.strip()
    usage = getattr(response, "usage", None)

    print("=" * 72)
    print("QUESTION:")
    print(USER_QUESTION)
    print()
    print("ANSWER:")
    print(content)

    print(f"Model:          {model_name}")
    print(f"tools called: {tools_called}" )
    print("=" * 72)
    print()

    print(f"Elapsed:        {elapsed:.2f}s")
    if usage is not None:
        # Attribute access works across LiteLLM versions; fall back to dict.
        prompt_tokens = getattr(usage, "prompt_tokens", None)
        completion_tokens = getattr(usage, "completion_tokens", None)
        total_tokens = getattr(usage, "total_tokens", None)
        if prompt_tokens is None and isinstance(usage, dict):
            prompt_tokens = usage.get("prompt_tokens")
            completion_tokens = usage.get("completion_tokens")
            total_tokens = usage.get("total_tokens")
        print(f"Prompt tokens:  {prompt_tokens}")
        print(f"Output tokens:  {completion_tokens}")
        print(f"Total tokens:   {total_tokens}")
        if completion_tokens and elapsed > 0:
            print(f"Throughput:     {completion_tokens / elapsed:.1f} tok/s")

    print()
    print("Day 1 smoke test: PASS")
    return 0


def handle_error(e: Exception) -> int:
    """Translate the most common failures into actionable messages."""
    msg = str(e).lower()
    print("Day 1 smoke test: FAIL")
    print()

    if "connection refused" in msg or "connection error" in msg or "failed to connect" in msg:
        print("Could not reach Ollama.")
        print("Fix: run `brew services start ollama`, wait 10 seconds, rerun.")
        print("Verify with: curl http://localhost:11434/api/tags")
    elif "not found" in msg and "model" in msg:
        print(f"Model `{MODEL.split('/', 1)[1]}` is not pulled yet.")
        print("Fix: run `ollama pull qwen2.5:14b-instruct-q8_0` and wait for it to finish.")
        print("Verify with: ollama list")
    elif "out of memory" in msg or "oom" in msg:
        print("Ollama ran out of memory loading the 14B model.")
        print("Fix: close memory-hungry apps, or try the 7B model by changing")
        print("     MODEL to `ollama/qwen2.5:7b-instruct-q8_0` at the top of this file.")
    else:
        print("Unexpected error:")
        print(f"  {type(e).__name__}: {e}")
        print()
        print("Copy this output and share it — we'll debug from here.")

    return 1


if __name__ == "__main__":
    sys.exit(main())
