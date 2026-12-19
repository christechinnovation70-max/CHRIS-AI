# Development roadmap

This roadmap is staged; later phases require review and explicit approval where noted. Phase 1 has established only project scaffolding and checks.

**Language scope:** CHRIS-AI specializes in Bemba and Nyanja only; English is a supporting language. Tonga, Lozi, and other Zambian languages are excluded.

## Phase 1 — Foundation (current)

- Repository layout, experimental JSON configuration, policy and planning documentation.
- Environment/resource inspection and lightweight standard-library validation.
- No model/tokenizer implementation and no training.

## Phase 2 — Tokenizer (not authorized / not started)

Proceed only after explicit user approval. Design and implement a tokenizer consistent with Bemba and Nyanja specialization and English support. Document normalization, Unicode behavior, special tokens, training corpus provenance, vocabulary construction, and reproducibility. Do not treat tokenizer creation as authorization to train model weights.

## Phase 3 — Data and evaluation plan

Inventory data sources and rights; obtain community and domain input; define privacy and retention controls; establish deduplication and train/validation/test split policy; create language-specific quality and safety evaluations. Keep raw datasets outside Git.

## Phase 4 — Model and training implementation

Finalize architecture and initialization from random values. Implement Python training, deterministic configuration capture, checkpoint handling, tests, and evaluation on suitable external compute. Run only after dataset, compute, and safety reviews. Do not use pretrained weights or external AI inference APIs.

## Phase 5 — C++ inference and ARMv7 optimization

Define a portable model format, implement and test C++17 inference, establish numerical parity against the Python reference, and profile memory/latency on target ARMv7 devices. No device results should be claimed until measured.

## Phase 6 — Android integration and release readiness

Build Kotlin/JNI application integration, on-device local inference, packaging, accessibility and usability testing, privacy/security review, and documented limitations. Release only after licensing, performance, safety, and community review.

## Phase 1 exit is not a training authorization

A successful validator confirms repository structure and policy guardrails only. It does not validate model quality, dataset readiness, feasibility on a specific phone, or readiness to train.
