# Comparison with similar projects

[Back to the README](../../README.md)

Paperless-AIssist runs beside Paperless-ngx and works on the documents you tag. These projects solve neighbouring problems. Their descriptions are taken from their own documentation as of December 2026.

| Project | What it does | Look at it if you want |
|---------|--------------|------------------------|
| [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) | The archive itself. Since 3.0 with optional AI suggestions for title, date, tags, correspondent and type, a chat with documents, and remote OCR through Azure AI. A workflow action can apply the suggestions automatically | Everything inside Paperless, without a second container |
| [Paperless-AI](https://github.com/clusterzx/paperless-ai) | Automatic metadata, questions across the whole archive with sources, local OCR with PaddleOCR, an MCP server. Also runs without Paperless-ngx | To ask your whole archive questions |
| [Zettelrobbe](https://github.com/admonstrator/zettelrobbe) (formerly paperless-ai-next) | Tags new documents on a schedule, with an OCR queue for documents with too little text and a snapshot to restore the old metadata | Automatic tagging with little to set up per document |
| [paperless-gpt](https://github.com/icereed/paperless-gpt) | OCR with LLMs, Google Document AI, Azure or Docling, searchable PDFs, links between related documents, manual review of suggestions, workflows with their own trigger tags | Better OCR text inside the PDF itself |

## When Paperless-AIssist fits

- You want to decide per document which steps run, with one tag per step.
- You want text and vision on different providers, for example Ollama for metadata and OpenAI for the few scans you tag for OCR.
- You want different custom fields per document type, each with its own prompt.
- You want unsure picks of correspondent and type to go to review.
- You want to start runs from cron, Home Assistant or an MCP client.

Paperless-AIssist does not answer questions across the whole archive and does not write a text layer into the PDF.
