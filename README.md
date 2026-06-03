# World Cup 2026 Forecaster

Agentic AI soccer match forecaster for UEFA Champions League 2025/26 knockouts and the FIFA World Cup 2026.

See the project plan in `../world-cup-2026-forecaster-plan.md` for scope, architecture, and timeline.

---

## Day 1 — Goal

Get a single AI question answered by a model running **entirely on your Mac**, through the same provider-router library (LiteLLM) we will use for the rest of the project. No API keys, no cloud cost, no internet dependency for the model call itself.

By the end of Day 1 you will have:

1. Ollama installed and running locally, with Qwen 2.5 models downloaded.
2. A Python project scaffold managed by `uv` (a fast, simple package manager).
3. A tiny script that sends a soccer question to Qwen and prints the answer, token counts, and timing.

If this works, everything in Week 1 is additive — more tools, better prompts, structured logging. The skeleton is already in place.

---

## Step 1 — Install the tools you need (on your Mac)

Open the **Terminal** app on your Mac (`Cmd+Space`, type "Terminal", hit Enter).

Paste these commands one at a time. After each one, wait for it to finish (prompt returns). If something errors, stop and share the error.

### 1a. Install Homebrew if you don't already have it

Check first: run `brew --version`. If it prints a version, skip ahead.

If not, install it:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

You may be asked for your Mac password. Homebrew is a package manager — it lets us install developer tools cleanly.

### 1b. Install `uv` (modern Python package manager)

```bash
brew install uv
```

`uv` manages Python versions, virtual environments, and packages in one tool. Much simpler than the traditional pip + venv dance.

### 1c. Install Ollama (the local model runner)

```bash
brew install ollama
```

### 1d. Start Ollama as a background service

```bash
brew services start ollama
```

This runs Ollama in the background. You can stop it anytime with `brew services stop ollama`. You do **not** need to keep a terminal window open for it.

Verify it's running:

```bash
curl http://localhost:11434/api/tags
```

You should see a JSON response (probably empty `{"models":[]}`). If you get a connection refused error, wait 10 seconds and try again.

### 1e. Pull the Qwen 2.5 models

These are the local models we'll use for the main agent (14B) and the critic (7B).

```bash
ollama pull qwen2.5:14b-instruct-q8_0
ollama pull qwen2.5:7b-instruct-q8_0
```

The 14B download is about 16 GB. It may take 10–40 minutes depending on your connection. The 7B is about 8 GB.

While this downloads, move on to Step 2.

Verify when done:

```bash
ollama list
```

You should see both models listed.

---

## Step 2 — Set up the Python project

In Terminal, navigate to the project folder:

```bash
cd ~/Documents/Claude/Projects/ai\ ideas/worldcup-forecaster
```

(The `\ ` escapes the space in "ai ideas". You can also wrap the path in quotes: `cd "~/Documents/Claude/Projects/ai ideas/worldcup-forecaster"`.)

Install project dependencies:

```bash
uv sync
```

This creates a virtual environment under `.venv/`, installs LiteLLM, Pydantic, and a few other libs listed in `pyproject.toml`. First run takes 10–30 seconds.

---

## Step 3 — Run the Day 1 smoke test

Still in the `worldcup-forecaster` folder, run:

```bash
uv run python scripts/01_hello_world.py
```

What should happen:

- The script prints what it's doing.
- It calls Qwen 2.5 14B locally through LiteLLM.
- It prints a soccer-related answer (two or three sentences).
- It prints timing and token counts at the end.

On your M5 Pro, expect the answer to take roughly 5–15 seconds the first time (model loading into memory) and 2–6 seconds on repeat runs.

If it works, Day 1 is done. Tell me what the output looked like and any surprises, and we'll move to Day 2 (adding real structured tool calls and the SQLite trace schema).

---

## Troubleshooting

**"Connection refused" or "Failed to connect to Ollama"**
Ollama isn't running. Run `brew services restart ollama`, wait 10 seconds, try again.

**"model 'qwen2.5:14b-instruct-q8_0' not found"**
The model didn't finish downloading. Check with `ollama list`. If missing, rerun the `ollama pull` command.

**"command not found: uv"**
Homebrew's install path isn't on your shell's PATH. Run `brew doctor` and follow suggestions, or restart Terminal.

**The answer comes back but is very slow (>30s)**
This is usually the first run while the model loads into RAM. Try running the script a second time. If still slow, check Activity Monitor for memory pressure — 24 GB should be fine, but close memory-hungry apps.

