# Clean Code Bot

CLI tool that refactors "dirty" code files into clean, documented, SOLID-compliant versions using LLM-powered analysis.

## Features

- **Chain of Thought refactoring** — the LLM analyzes issues before proposing fixes
- **SOLID principles** — output follows Single Responsibility, Open/Closed, etc.
- **Comprehensive docs** — adds docstrings, type hints, and inline comments
- **Prompt injection protection** — input sanitization blocks embedded attack patterns
- **Multi-provider** — supports OpenAI (GPT-4o-mini) and Groq (Llama 3.3 70B, free tier)
- **Auto language detection** — from file extension (Python, JS, TS, Java, Go, etc.)

## Setup

```bash
cd clean-code-bot
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your API key:

```bash
cp .env.example .env
# Edit .env with your key
```

## Usage

```bash
# Basic — prints refactored output to terminal
python clean_code_bot.py examples/before_example.py

# Save to file
python clean_code_bot.py examples/before_example.py -o refactored.py

# Override language detection
python clean_code_bot.py myfile.txt -l javascript

# Use a specific model
python clean_code_bot.py app.py -m gpt-4o

# Raw markdown output (no rich formatting)
python clean_code_bot.py app.py --raw
```

## Examples

See `examples/` for before-and-after samples:

| File | Description |
|------|-------------|
| `before_example.py` | Messy invoice processor with magic numbers, poor names, no docs |
| `after_example.py` | Refactored version: enums, dataclasses, docstrings, type hints |

## Security

Input files are validated before being sent to the LLM:

- **Size limit** — rejects files over 100 KB
- **Injection detection** — scans for common prompt injection patterns
- **Null byte stripping** — removes embedded null characters
- **System prompt hardening** — instructs the LLM to treat all input as code only

## Project Structure

```
clean-code-bot/
├── clean_code_bot.py   # CLI entry point
├── prompts.py          # CoT prompt templates
├── llm_client.py       # OpenAI / Groq client abstraction
├── sanitizer.py        # Input validation & injection detection
├── requirements.txt
├── .env.example
└── examples/
    ├── before_example.py
    └── after_example.py
```
