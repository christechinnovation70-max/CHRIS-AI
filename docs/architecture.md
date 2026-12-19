# Architecture

CHRIS-AI targets Bemba and Nyanja; English is a supporting language. Tonga and Lozi are outside the project scope. The starting point is the pretrained HuggingFaceTB/SmolLM2-360M model, retaining its original tokenizer and weights. External AI inference APIs are not part of the intended offline deployment.

The Phase 1 integration downloads an immutable source revision and loads it with Hugging Face Transformers, inspecting configuration, tokenizer, parameter count and a local SHA-256 file inventory. The registry separates upstream, continued-pretraining, instruction-tuned and production stages, none of which are yet CHRIS-AI releases. The script and local inventory do not prove upstream provenance without independently trusted hashes. No checkpoint has been loaded in this environment.

Future work, not yet implemented: language assessment, licensed datasets, continued pretraining, supervised fine-tuning, evaluation, conversion and C++17 inference, Kotlin/JNI Android application and ARMv7 device testing. No deployment performance is claimed. Historical environment/feasibility reports record the old proposal and are not the current model design.
