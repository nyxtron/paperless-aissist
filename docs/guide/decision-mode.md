# Decision mode

[Back to the README](../../README.md)

In decision mode the model picks correspondent and document type from your Paperless lists, and AIssist reads how probable each answer was. Without it, the model names them in a free-text reply. Decision mode is off by default and can be switched on for each of the two fields.

## How a decision is made

| Answer | What happens |
|--------|--------------|
| An entry at or above the threshold (default 0.9) | The field is set |
| An entry below the threshold | The field stays as it is, the document gets the review tag |
| "None of these" | The field stays as it is, the document gets the review tag. For the correspondent see below |

The review note also names what else the model weighed, e.g. `Also considered: Rechnung 10.0%`. A later run that decides every field with decision mode on takes the review tag off again.

If the model is sure that no correspondent fits, the normal correspondent prompt is asked once for the sender:

- With **Create New Correspondents** on, the sender is created through the usual checks instead. A name that already exists in Paperless goes to review.
- With it off, nothing is created and the review note shows the name as a suggestion.
- A correspondent prompt that may only answer with names from the list never names a new sender, so its note stays without a suggestion.

## Set it up

1. Create the review tag in Paperless, `ai-review` by default. While it is missing, a run stops at the first document that needs a decision, writes nothing to that document and says why on the Process page. The settings show whether the tag exists.
2. Merge list entries that mean the same thing, like a document type `Rechnung` next to `Invoice` or one sender under two spellings. Probability cannot tell them apart: the model takes the one listed first, often with high confidence.
3. Open **Configuration → LLM/Vision → Decision mode** and switch on the fields you want.
4. Pick the decision model. It can be the main model (leave the provider at **Same as main model**; only the model name may differ, e.g. `nimble` on the same Ollama) or have its own connection.
5. Press **Test decision model**. It sends a sample question and shows the answer with its probability, or why the text prompt would be used.

Everything there takes effect from the next document.

## Which models work

| Provider | Works with |
|----------|------------|
| Ollama | Any instruct model via letters, `nimble` via its own format, decision models such as `d3` or `clef-flash` via `/v1/systemone` |
| OpenAI | Models that return token probabilities. Reasoning models such as `gpt-6-luna` need **Turn reasoning off** in the decision model settings |
| LM Studio, vLLM | Through the OpenAI setting |
| OpenRouter | The providers that return log-probabilities |
| Grok | Not supported |

Where it cannot work, the field falls back to the normal text prompt and the log says why.

On 60 documents of a German archive with the English default questions, these were right:

| Model | Correspondent | Document type |
|-------|---------------|---------------|
| `qwen2.5:7b` (letters) | 57 of 60 | 56 of 60 |
| `nimble` | 58 of 60 | 55 of 60 |

Nimble wrote no wrong correspondent at 0.9 or above. `qwen2.5:7b` did once, a product brand on a shop invoice, so expect the odd confident miss with a 7B model.

## Formats and prompts

Each field has its own question, by default `Who sent this document (the correspondent)?` and `What type of document is this?`. The **Auto** format picks one of these for the model:

- **Letters:** each option gets a letter and the model answers with one letter. The two letter prompts are on the Prompts page and take `{content}`, `{question}` and `{options}`.
- **Nimble:** the format is fixed, and Ollama adds the model's own system prompt. AIssist sends the text below plus `Requested field: "field"`.
- **SystemOne:** each option is sent with its name as the description, one question per request. With several questions in one request, the other options colour each answer (measured on Ollama 0.35).

```
{"context": …, "schema": [{"name": "field", "description": <question>, "choices": [
  {"code": "A", "value": <option>, "description": <option>}, …,
  {"code": …, "value": "None of these", "description": "The right answer is not in this list."}]}]}
```

![Processing log with the probability of each decision](../screenshots/process-result.png)

The processing log keeps each decision with its probability and the request without the document text. The chat preview shows the full request.
