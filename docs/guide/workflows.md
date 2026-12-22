# Workflows and tags

[Back to the README](../../README.md)

Each document tagged with `ai-process` runs the standard metadata pipeline using the existing text from Paperless. Vision OCR is intentionally tag-controlled because it is slower and can be more expensive. Add `ai-ocr` when you want Paperless-AIssist to re-read the PDF with a vision model.

1. **Title** generates a document title
2. **Classification** detects correspondent, document type, and tags; in [decision mode](decision-mode.md) correspondent and document type are picked with a probability, and an unsure pick leaves the field for review
3. **Custom field extraction** extracts structured data into Paperless custom fields
4. **Tag swap** removes whichever trigger tag(s) were present, adds `ai-processed`, and in decision mode adds or removes the review tag

## Failed documents

If a document fails because of the document itself, for example it has no text or a page could not be read to the end, its trigger tags are swapped for `ai-failed` and the next runs leave it alone. Add a trigger tag again to retry; a run that succeeds takes `ai-failed` off. Paperless-AIssist creates the tag if it does not exist, and **Configuration → Server → Failed Tag** names a different one. When the AI provider is down or refuses the request, the trigger tags stay and the document is tried again on the next run.

## New correspondents

Classification only picks from what already exists in Paperless. If you switch on **Configuration → Advanced → Create New Correspondents**, the correspondent step creates one when nothing matches, after a duplicate check against the server. Paperless gives a created correspondent to the API user, so in a multi-user setup nobody else sees it; **Owner of New Correspondents** lets you pick "Nobody" to make it visible to all users, and **Matching for New Correspondents** sets the Paperless matching algorithm on it. All three are off by default and only apply to correspondents created from then on.

## Step tags

Instead of running the full pipeline with `ai-process`, you can tag a document with one or more step tags to run only those steps. They are listed in the [README](../../README.md#tags). Several can be combined on one document, and all names can be changed in the configuration.

### Common combinations

| Tags | Result |
|------|--------|
| `ai-ocr` + `ai-process` | Vision OCR first, then the standard metadata pipeline |
| `ai-ocr` + `ai-ocr-fix` | Vision OCR first, then OCR correction |
| `ai-ocr` + `ai-date` | Vision OCR first, then document date detection |
| `ai-ocr` + `ai-ocr-fix` + `ai-process` | Vision OCR, OCR correction, then the standard metadata pipeline |

## OCR correction and long documents

OCR correction is guarded for long documents. If the document text is longer than **OCR Fix Max Chars**
(default `10000`), the `ai-ocr-fix` step is skipped and the original document text is kept. This
prevents a shortened LLM result from replacing full multi-page OCR output. The limit can be changed in
**Configuration → Advanced** or with the optional `OCR_FIX_MAX_CHARS` environment variable.

Legacy override tags `force_ocr` and `force-ocr-fix` are still supported for compatibility. For new workflows, prefer `ai-ocr` and `ai-ocr-fix`.

## Notes on single steps

When `ai-fields` runs without `ai-document-type`, the processor reads the document's current document type from Paperless and uses it to match any active `type_specific` prompts. You do not need to add `ai-document-type` just to get type-specific field extraction to work.

`ai-date` updates the Paperless document date (`created_date` concept). It does not change when the file was added to Paperless or imported. Low-confidence or ambiguous model results are logged but not written.

## Queue and parallel documents

![Queue on the Process page](../screenshots/process-queue.png)

Documents tagged with any modular tag are picked up by the scheduler and the process queue alongside `ai-process` documents.

Up to **3 documents** are processed in parallel by default. The limit can be changed in **Configuration → Advanced → Parallel Documents**. Set it to `1` for sequential processing on low-power hardware, e.g. when a single machine runs both the vision and text models in Ollama. Each run logs the active limit.
