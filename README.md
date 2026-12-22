# Paperless-AIssist

AI document processing for [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) that you control with tags. Tag a document with `ai-process` to give it a title, correspondent, document type, tags and custom fields, or use a tag like `ai-title` or `ai-ocr` to run a single step.

Text and vision models are set separately, so metadata can run on a local [Ollama](https://ollama.com) while a paid model reads only the scans you tag for OCR. Works with Ollama, OpenAI, Grok (xAI), OpenRouter and OpenAI-compatible servers such as LM Studio or vLLM.

![Chat with a document and the preview of its changes](https://raw.githubusercontent.com/nyxtron/paperless-aissist/main/docs/screenshots/chat.png)

## Features

- Title, correspondent, document type, tags and document date from the document text
- Custom fields, with their own prompts per document type if you like
- Vision OCR for scans, with an optional correction step
- [Decision mode](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/decision-mode.md): correspondent and type with a probability, unsure picks go to review
- Editable prompts for every step, with samples to start from
- Chat with a document, and a preview that changes nothing in Paperless
- Scheduler, [REST API and MCP server](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/api.md)
- Web UI in English and German with dark mode and optional login

## Quick start

```yaml
services:
  paperless-aissist:
    image: nyxtronlab/paperless-aissist:latest
    container_name: paperless-aissist
    ports:
      - "8000:8080"
    environment:
      - PUID=1000
      - PGID=1000
    volumes:
      - paperless-aissist-data:/app/data
    restart: unless-stopped

volumes:
  paperless-aissist-data:
```

Set `PUID` and `PGID` to your host user and group, especially on Unraid. Start it with `docker compose up -d`, then:

1. Open **http://localhost:8000** and go to **Configuration**. Enter the URL and API token of your Paperless-ngx.
2. Choose provider and model under **LLM/Vision**. `qwen3:8b` for text and `benhaotang/Nanonets-OCR-s:latest` for OCR are good local choices, more in [Models and providers](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/models.md).
3. Create the tags `ai-process` and `ai-processed` in Paperless-ngx.
4. Tag a document with `ai-process` and press **Process All** on the Process page, or switch on the scheduler.

Ollama on the same machine is reachable at `http://host.docker.internal:11434` with Docker Desktop. On Linux use the LAN IP of the host or `172.17.0.1`.

All settings are made in the web UI and stored in the volume.

## Tags

| Tag | What runs |
|-----|-----------|
| `ai-process` | Title, correspondent, document type, tags and custom fields, using the text Paperless already has |
| `ai-ocr` | Vision OCR |
| `ai-ocr-fix` | Correction of OCR errors |
| `ai-date` | Document date |
| `ai-title` | Title |
| `ai-correspondent` | Correspondent |
| `ai-document-type` | Document type |
| `ai-tags` | Tags |
| `ai-fields` | Custom fields |

Tags can be combined: `ai-ocr` with `ai-process` reads the scan first and then fills in the metadata. Afterwards the trigger tags are replaced by `ai-processed`, or by `ai-failed` if the document could not be processed. All names can be changed in the configuration.

## Documentation

- [Workflows and tags](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/workflows.md): the steps, tag combinations, failed documents, new correspondents
- [Models and providers](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/models.md): recommended models, context window, PDF input
- [Decision mode](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/decision-mode.md): setup, supported models, review tag
- [Prompts](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/prompts.md): prompt types, custom fields, samples
- [Automation API and MCP](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/api.md): cron, Home Assistant, Claude Desktop, opencode
- [Authentication](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/authentication.md): login with your Paperless-ngx account
- [Comparison with similar projects](https://github.com/nyxtron/paperless-aissist/blob/main/docs/guide/comparison.md)

## Contributing

Issues and pull requests are welcome. The backend is Python with FastAPI and SQLite, the frontend React with TypeScript. To add a language, add a JSON file with the keys of `en.json` to `frontend/src/locales`.

## License

[MIT](https://github.com/nyxtron/paperless-aissist/blob/main/LICENSE)
