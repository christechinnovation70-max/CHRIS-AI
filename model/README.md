# Foundation model integration

The intended source is `HuggingFaceTB/SmolLM2-360M`. No real checkpoint or CHRIS-AI weights have been acquired or verified. The original tokenizer and weights must be preserved. License, attribution and revision remain unverified.

Use [the acquisition and offline import guide](../docs/MODEL_ACQUISITION.md). The external import layout is in [imports](imports/README.md). The local loader checks an independently authenticated SHA-256 manifest before loading with no network fallback; a hash manifest alone cannot establish upstream provenance. Keep all artifacts outside Git.
