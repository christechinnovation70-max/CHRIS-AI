# CHRIS-AI

CHRIS-AI is an independently developed, decoder-only Transformer project for **Bemba (bem) and Nyanja (nya) only**. **English (eng) is a supporting language**. Tonga, Lozi, and other Zambian languages are explicitly out of scope.

The model is intended to be developed **from random initialization**. The project does not permit pretrained model weights or external AI inference APIs. Training is planned for suitable external computing resources; Android devices are intended for local inference.

> **Phase 1 foundation:** this repository currently contains project structure, experimental configuration, documentation, and lightweight validation only. There is no tokenizer, model implementation, training code, inference engine, Android application, or trained model yet. No training has started.

## Repository map

- `configs/` — initial experimental model, training, and mobile settings.
- `datasets/` — policy and placeholders; corpora are not included.
- `tokenizer/`, `model/`, `training/` — future implementation areas; no implementation is claimed.
- `inference/cpp/` — planned C++17 inference area.
- `android/` — planned Kotlin/JNI application area targeting ARMv7.
- `tests/` — validation and future test coverage.
- `benchmarks/` — future benchmark code and reports; generated results are ignored.
- `docs/` — architecture, roadmap, data policy, environment, feasibility, and model-card documentation.
- `scripts/validate_project.py` — stdlib-only structural and policy checks.

## Validate the project foundation

Requires Python 3.11 or newer; the check itself uses only the Python standard library.

```sh
python3 scripts/validate_project.py
```

## Development principles

1. Build language coverage only for Bemba and Nyanja; English remains supporting.
2. Train model weights from random initialization. Do not add pretrained weights or external inference APIs.
3. Keep raw/processed datasets, secrets, checkpoints, and generated weights out of Git.
4. Make configuration assumptions explicit and validate changes before implementation.
5. Do not start training until data, compute, evaluation, and safety plans are reviewed.

See [`docs/architecture.md`](docs/architecture.md), [`docs/dataset_policy.md`](docs/dataset_policy.md), and [`docs/development_environment.md`](docs/development_environment.md) for details.
