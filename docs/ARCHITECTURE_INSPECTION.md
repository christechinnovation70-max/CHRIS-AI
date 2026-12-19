# Architecture inspection report — awaiting verified checkpoint

This is a report template, **not an inspection result**. Source expected: `HuggingFaceTB/SmolLM2-360M`. The exact revision, upstream architecture, parameter count, tokenizer and license have not been verified in this environment. No real model has been loaded or benchmarked.

| Field to record after verification | Current result |
|---|---|
| Official source and full immutable revision | Not verified |
| Manifest provenance, file hashes and sizes | Not verified |
| Model card, license and attribution | Not verified |
| Model type and full config (layers, dimensions, attention, context) | Not inspected |
| Count of actual loaded parameters; embedding tying | Not inspected |
| Tokenizer class, vocabulary, special tokens, tokenizer config | Not inspected |
| Decode/encode, Unicode, punctuation, apostrophe and long-word checks | Not measured |
| Bemba, Nyanja and mixed-language tokenization | Not assessed; fixtures empty |
| CPU load and generation timing, process peak RSS and environment | Not measured |
| Android/ARMv7 behavior | Not measured |

After verification, run the gated integration test and baseline as documented in [REAL_MODEL_INTEGRATION_CHECKLIST.md](REAL_MODEL_INTEGRATION_CHECKLIST.md). Review the baseline config and tokenizer fields against the official model card, including embedding tying manually. Attach the real report and explain discrepancies; do not substitute expected or synthetic values. Bemba/Nyanja suitability cannot be inferred from token counts alone.
