# Model card — CHRIS-AI (planned model)

## Status

This is a planning card for a model that does not yet exist. Phase 1 contains no tokenizer, model implementation, trained weights, or evaluation results. No training has started. Do not interpret experimental values in `configs/` as a released model specification.

## Intended scope

The planned decoder-only Transformer specializes in **Bemba and Nyanja only**. **English is a supporting language**. Tonga, Lozi, and other Zambian languages are explicitly excluded. The planned use is local inference on Android, with an ARMv7 target under investigation.

## Development and restrictions

The model is intended to be developed from random initialization using Python training on suitable external computing resources. Pretrained model weights and external AI inference APIs are not permitted. Intended mobile inference is local, via a future C++17 runtime and Kotlin/JNI integration.

## Performance and risks

No capabilities, accuracy, latency, memory footprint, safety performance, fairness, or language coverage have been measured. Low-resource language data availability, orthographic variation, dialect representation, rights/consent, code-switching, hallucinations, and harmful output are anticipated risks requiring data governance, native-speaker review, and evaluation. Suitability for high-stakes use has not been assessed and must not be assumed.

## Updates required before release

Document exact training data sources and licenses, architecture and initialization, training setup, evaluation methods/results broken down by language and domain, known limitations, intended-use boundaries, safety mitigations, model file provenance, and contact/takedown process. Release requires relevant legal, privacy, safety, and community review.
