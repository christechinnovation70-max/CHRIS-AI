# Foundation model integration

Source: `HuggingFaceTB/SmolLM2-360M`. Preserve the pretrained tokenizer and weights. No CHRIS-AI weights exist. Review the upstream model card, license and attribution at the selected revision before use; these have not been verified in this sandbox.

On a trusted network-enabled machine with adequate RAM and storage, create a Python 3.11 environment and install `requirements-foundation.txt`. Direct dependencies are pinned, but transitive dependencies are not locked; generate a platform-specific lock before reproducible production use. Obtain and independently verify the full immutable upstream commit SHA, then run:

```sh
python src/model/foundation.py --revision FULL_40_CHARACTER_COMMIT_SHA --cache-dir /path/to/external/cache --output /path/to/external/report.json
```

The program restricts the source, disables remote code execution, loads local safetensors, checks architecture and approximate parameter count, and records configurations, tokenizer metadata and SHA-256 hashes. These hashes are a local inventory, not authenticated upstream checksums; independently compare them to trusted values. Preserve the report and verified license/attribution alongside experiment records, outside Git if sensitive. Model loading and the pinned dependency combination have not yet been tested against the actual checkpoint; a successful unit test is not such a verification. Do not commit downloaded artifacts.
