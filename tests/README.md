# Tests

- `python scripts/validate_project.py` checks the existing stdlib structure and policies.
- `python -m unittest discover -s tests/unit -v` tests manifest, layout, tampering and mocked integration behavior without ML dependencies.
- After `pip install -r requirements-foundation.txt`, run `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python -m unittest discover -s tests/integration -v`. This generates and loads a tiny synthetic Llama safetensors checkpoint and tokenizer; it does not use or validate real SmolLM2 weights. The integration test is skipped if the dependencies are absent.
