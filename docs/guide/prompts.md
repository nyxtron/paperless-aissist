# Prompts

[Back to the README](../../README.md)

All processing steps are driven by configurable prompts managed in the **Prompts** page of the web UI.

![Prompt Manager](../screenshots/prompts.png)

## Prompt Types

| Type | Purpose |
|------|---------|
| `title` | Generates a document title |
| `correspondent` | Detects the correspondent from your Paperless list |
| `document_type` | Classifies the document type |
| `decision_correspondent` | Picks the correspondent by letter in decision mode (`{content}`, `{question}`, `{options}`) |
| `decision_document_type` | Picks the document type by letter in decision mode (`{content}`, `{question}`, `{options}`) |
| `tag` | Assigns tags from your Paperless list |
| `date` | Detects the original document date for Paperless `created_date` |
| `extract` | Extracts custom fields for all documents (expects JSON response) |
| `type_specific` | Extracts custom fields for one specific document type only |
| `ocr_fix` | Corrects OCR errors before classification |
| `vision_ocr` | System prompt sent to the vision model for OCR text extraction. Customise in the Prompts UI; seeded automatically from `examples/prompts/vision-ocr.json` |
| `classify` | Legacy combined classification, detects correspondent, type, and tags in a single LLM call |

## Classification Modes

**Individual mode** (recommended): the `correspondent`, `document_type`, and `tag` prompts run as separate steps. Use this for best accuracy.

**Combined mode** (legacy fallback): a single `classify` prompt handles all three in one call. Only runs if none of the individual prompts are active.

## Custom Field Extraction

Both `extract` and `type_specific` can be active at the same time. Their results are **merged**, with `type_specific` taking precedence on conflicts. This lets you define global fields via `extract` and add document-type-specific fields via `type_specific`.

The **Document Type Filter** on a `type_specific` prompt limits it to run only when the document is classified as that type. For example: `document_type_filter = Rechnung` runs the prompt only for invoices.

`type_specific` requires a known document type to decide whether to run. When the `document_type` prompt (or `classify`) is active, it uses the newly detected type. When running `ai-fields` alone, the processor falls back to the document's existing document type in Paperless, so type-specific extraction works without also adding `ai-document-type`.

Monetary fields are written the way Paperless stores them: `104,99 €` or `1.234,56 EUR` becomes `EUR104.99` or `EUR1234.56`, and a bare number takes the field's default currency. A value that is not exactly one readable amount (two numbers, words around it, or `1.679`, which could be a thousand or three decimals) is left out with a warning in the log, and the rest of the document is still written.

Prompts see every custom field defined in Paperless via `{custom_fields_list}`. Use `{document_custom_fields_list}` instead to offer only the fields already assigned to the document. That is useful when a Paperless workflow assigns fields per document type and the LLM should not fill anything else.

## Load Samples

Use the **Load Samples** button in the Prompts UI to add any missing built-in sample prompts. Existing prompts are not blindly overwritten during upgrades: unchanged sample prompts can be updated automatically, while edited, legacy, and custom prompts are preserved. The Prompt Manager shows each prompt's sample status, and a single prompt can be replaced manually with its bundled sample from the edit dialog.
