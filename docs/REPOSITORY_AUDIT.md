# Repository audit — before implementation

Date: 2026-12-19. Current branch started at main `74edf4a`; integration target `origin/Development` was `20ee885e6c878d034d87690a8a039130c68dd04e`. The complete tracked trees and all Development Phase 1 files were inspected. Development contains 22 files; main contains only README.md. Development's historical resource report describes its earlier inspection, not the current branch state.

## Existing architecture and status

The existing Phase 1 is a planning foundation: JSON model/training/mobile settings, repository and data policies, placeholders for tokenizer, model, training, C++ and Android, a Python standard-library validator, and a GitHub Actions Python 3.11 validation workflow. No model, tokenizer, training, evaluation, native runtime, Android app, dataset, or checkpoint exists. The existing validator passed on an archive of Development. Its ignore rules cover weights, corpora, credentials and build outputs.

## Conflicts and compatibility

- README, architecture, model card, roadmap and model README prescribe random initialization and prohibit pretrained weights. The validator enforces that obsolete policy and forbids Transformers and Hugging Face Hub dependencies. The new specification explicitly supersedes it.
- `configs/model.json` describes a hypothetical 35M-parameter model and 16k vocabulary, not SmolLM2-360M; these values must not be mistaken for the foundation configuration. Training and mobile settings remain unverified planning values.
- The old roadmap's phases and tokenizer-creation direction conflict with the new staged plan and preservation of the pretrained tokenizer. Historical environment and feasibility reports should remain historical, not treated as current model facts.
- The existing implementation requires only Python 3.11 standard library. The environment has Python 3.11.2 but no installed torch, transformers, huggingface-hub or safetensors. The new integration must explicitly pin and test its dependencies in a suitable environment.
- The only existing GitHub Action runs the validator; it does not test checkpoint loading or inference.
- Development exists and is the requested PR target, but the GitHub default shown by the historical report is main. No default-branch change is authorized.

## Constraints and decisions before implementation

Preserve Development's history, validation of useful structure, language scope and ignore rules while revising only the policies/configuration contradicted by the new brief. This session must work on its already assigned branch, not create a second feature branch. No training or later phase work is authorized. `huggingface.co` access failed in this sandbox; checkpoint download, actual model load, architecture/parameter count, tokenizer inspection, license, and upstream revision/integrity must be verified in a network-enabled environment rather than asserted. Record test and provenance limitations honestly.
