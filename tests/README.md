# Tests

- `python scripts/validate_project.py` checks the existing stdlib structure and policies.
- `python -m unittest discover -s tests/unit -v` tests manifest, layout, tampering and mocked integration behavior without ML dependencies.
- After `pip install -r requirements-foundation.txt`, run `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python -m unittest discover -s tests/integration -v`. This generates and loads a tiny synthetic Llama safetensors checkpoint and tokenizer; it does not use or validate real SmolLM2 weights. The integration test is skipped if the dependencies are absent.
- `test_real_checkpoint.py` is opt-in (`CHRIS_REAL_MODEL=1` plus reviewed snapshot, manifest and provenance paths and both offline flags); it is skipped by default. See `docs/REAL_MODEL_INTEGRATION_CHECKLIST.md`. The synthetic test also exercises the baseline harness with generated synthetic weights; this does not measure SmolLM2.
