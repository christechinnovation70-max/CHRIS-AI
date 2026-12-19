# Architecture

## Scope and language contract

CHRIS-AI specializes in **Bemba and Nyanja only**. **English is a supporting language**, not a third specialization. Tonga, Lozi, and all other Zambian languages are excluded from the project's supported-language scope. This scope governs intended data collection, evaluation, and product claims.

## Intended system (planned, not implemented)

- **Model family:** decoder-only Transformer with autoregressive next-token prediction.
- **Training:** Python, on suitable external computing resources. Parameters are to use random initialization; pretrained model weights are prohibited.
- **Inference:** a C++17 runtime, called from a planned Kotlin Android app through JNI.
- **Mobile target:** ARMv7 (`armeabi-v7a`), with local on-device inference. External AI inference APIs are prohibited.
- **Tokenizer:** not designed or implemented in Phase 1. Vocabulary-dependent architecture choices remain provisional until Phase 2.

The architecture and configuration do not represent a working model or benchmarked design. There are no model weights, tokenizer, Python training implementation, C++ runtime, Android app, or JNI code in the Phase 1 foundation.

## Initial experimental configuration

`configs/model.json` provides an initial discussion point: vocabulary 16,000, context 512, 512-dimensional embeddings, 8 attention heads, 8 layers, and an approximate 35-million-parameter target. These are **experimental assumptions**, not measured or approved requirements. The actual parameter count depends on implementation choices including embedding tying, feed-forward width, and vocabulary design. No training should begin based only on these values.

`configs/mobile.json` records an unverified 512 MiB planning budget and leaves model serialization and quantization undecided. Format design must precede any export/runtime integration.

## Key design gates before implementation

1. Agree tokenizer scope and normalization only after Phase 1 approval.
2. Establish licensed, consented, documented, representative data and leakage-resistant splits.
3. Specify architecture details, parameter accounting, initialization, and an evaluation protocol.
4. Benchmark candidate precision/quantization and memory use on actual ARMv7 hardware.
5. Define a safe, versioned model file format and JNI lifecycle/error handling.
6. Review privacy, safety, cultural consultation, and limitations before release.
