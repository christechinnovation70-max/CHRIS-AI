# CHRIS-AI

CHRIS-AI will adapt the pretrained **HuggingFaceTB/SmolLM2-360M** model for Bemba and Nyanja, with English as a supporting language. Tonga, Lozi and other Zambian languages are outside the project scope. The project does not rely on external AI inference APIs for deployment. Original weights and tokenizer are retained initially; no model training has occurred.

**Phase 1 is incomplete:** repository audit and a checkpoint-inspection integration exist, but downloading and actually loading the upstream checkpoint could not be tested in this environment. No language performance or Android feasibility is established. See [audit](docs/REPOSITORY_AUDIT.md), [architecture](docs/architecture.md), [model card](docs/model_card.md), and [foundation guide](model/README.md).

```sh
python3 scripts/validate_project.py
python3 -m unittest discover -s tests/unit -v
```

Data, checkpoints, model weights and secrets must stay out of Git. Later phases require approval and actual measurement; do not interpret placeholders as completed work.
