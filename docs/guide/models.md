# Models and providers

[Back to the README](../../README.md)

The provider is selected per model under **Configuration → LLM/Vision**. Ollama runs locally; OpenAI, Grok, and OpenRouter require an API key. The vision model can use a different provider than the main LLM, for example Ollama for text and OpenAI for vision. [Decision mode](decision-mode.md) can also use a model or connection of its own.

| Provider | API Base URL | Notes |
|----------|-------------|-------|
| Ollama | `http://localhost:11434` | Local, no API key needed. From inside Docker use `http://host.docker.internal:11434` (Docker Desktop) or the LAN IP of the host |
| OpenAI | `https://api.openai.com/v1` | Requires API key |
| Grok (xAI) | `https://api.x.ai/v1` | Requires API key |
| OpenRouter | `https://openrouter.ai/api/v1` | Requires API key; use provider/model names |

> OpenAI-compatible endpoints (e.g. LM Studio, vLLM) also work. Set the provider to `openai` and point the URL at your local server.

![LLM settings](../screenshots/config.png)

## Text models

| Provider | Model | Notes |
|----------|-------|-------|
| Ollama | `qwen3:8b` | Recommended local, fast, strong multilingual support |
| Ollama | `qwen2.5:7b` | Lighter option for slower hardware |
| OpenAI | `gpt-6-luna` | OpenAI's replacement for `gpt-4o-mini`, which it shuts down on January 14, 2027. Temperature `1` is the only one it takes |
| Grok | `grok-3-mini` | xAI alternative |
| OpenRouter | `openai/gpt-4o-mini` | OpenRouter model namespace |

## Vision models (OCR)

| Provider | Model | Notes |
|----------|-------|-------|
| Ollama | `benhaotang/Nanonets-OCR-s:latest` | Recommended local. Set **Vision Context Window** to 16384, with the model's own 4,096 a dense scan is cut short |
| Ollama | `hf.co/ggml-org/LightOnOCR-2-1B-GGUF:Q8_0` | About twice as fast and 1.1 GB, read German scans as well as Nanonets in my test. Ignores the OCR prompt and writes tables as HTML |
| Ollama | `qwen2.5vl:7b` | Good text extraction |
| OpenAI | `gpt-4o` | Supports native PDF with the official OpenAI API |
| Grok | `grok-2-vision-1212` | xAI vision alternative |
| OpenRouter | `openai/gpt-4o` | Uses page images for portable vision input |

Pull Ollama models before use:

```bash
ollama pull qwen3:8b
ollama pull benhaotang/Nanonets-OCR-s:latest
```

## Generation settings

The main LLM and Vision OCR model each have their own generation settings:

- **Temperature** controls randomness. Lower values are more deterministic; `0.0`–`0.3` is recommended for document metadata and OCR. OpenAI's reasoning models such as `gpt-6-luna` refuse anything but `1`. Their requests then go out without a temperature; set it to `1` to save the refused first one.
- **Max Output Tokens** optionally limits response length. Leave it empty to use the provider default. For Ollama, this is sent as `num_predict`; for OpenAI-compatible providers it is sent as `max_tokens`, for OpenAI itself as `max_completion_tokens`.
- **Context Window** is Ollama-only and maps to `num_ctx`. Increase it for large documents, many correspondents/tags, or long prompts. Left empty, Ollama uses its own default, often only 4,096 tokens and not the model's maximum, and cuts a longer prompt without an error. This is different from Max Output Tokens: `num_ctx` controls how much input context the model can see, while `num_predict` controls how long the answer may be.

## PDF input for vision models

For the official OpenAI API, Paperless-AIssist can send PDFs natively. For local OpenAI-compatible runtimes such as LM Studio, vLLM, llama.cpp, oMLX, or Ollama's OpenAI-compatible endpoint, use **Page images** so each PDF page is rendered locally and sent as an image input.

The default **Auto** mode uses native PDF for `api.openai.com` and page images for other OpenAI-compatible API bases.

## Context window on Ollama

Ollama does not reject a prompt that is longer than its context window. It
keeps the end, drops the start with the instructions and the lists of
correspondents, types and tags, and answers anyway. Paperless-AIssist notices
this and marks the step with a note in the processing view, the chat preview
and the log. When you see it, or when Ollama returns `400 Bad Request` for large
documents, increase the **Context Window** setting in the web UI. It sends
Ollama `num_ctx` for text and Vision OCR requests and applies from the next
document on, without a restart.

A scanned A4 page alone takes 2,000 to 3,000 tokens of context, so set
**Vision Context Window** to 16384 for Vision OCR. On Ollama a page may write up
to 4,096 tokens unless **Vision Max Output Tokens** says otherwise. A model that
starts repeating itself stops there, and the document shows up as failed in the
log with the setting that ran out, instead of running into the timeout.
