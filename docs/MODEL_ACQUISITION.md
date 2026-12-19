# SmolLM2-360M acquisition and offline import

**Status: prepared only.** `HuggingFaceTB/SmolLM2-360M` has not been downloaded, inspected, licensed, imported, or verified in this environment. No revision or model hashes have been established. Do not train until acquisition, provenance review, transfer verification, and the real local loading check pass. This workflow is separate from training. Do not use unofficial mirrors or bypass network restrictions or TLS verification.

## 1. Trusted acquisition host

Use an authorized host with normal HTTPS certificate validation and network access to the official Hub and its actual download endpoints. Install the pinned direct dependencies from `requirements-foundation.txt` in Python 3.11. Lock the transitive dependencies for the acquisition environment and record the lock; the repository pins are not a complete lock. Do not store tokens. Query the exact repository *without credentials*; `token=False` prevents use of cached credentials:

```python
from huggingface_hub import HfApi, snapshot_download
api = HfApi(token=False)
info = api.model_info("HuggingFaceTB/SmolLM2-360M", files_metadata=True, token=False)
print("revision:", info.sha)
print("private:", info.private, "gated:", info.gated)
# Only after checking public access and recording the full 40-character info.sha:
path = snapshot_download(repo_id="HuggingFaceTB/SmolLM2-360M", revision=info.sha, token=False)
print("official cached snapshot:", path)
```

An API success is not automatically proof that every file can be downloaded anonymously; confirm the complete snapshot succeeds. Review the official `README.md` model card and any license files at that same revision, record the authors, source, full revision, exact license and required notices/attribution in `MODEL_PROVENANCE.json`. Apache-2.0 is expected by the brief but **not yet verified**; do not assert it until the official card and license are reviewed. Keep copies of relevant notices. For LFS files, compare locally computed SHA-256 with independently obtained official revision-specific LFS `sha256` metadata (`info.siblings[*].lfs` when available); record each comparison and source. Where upstream SHA-256 is absent, explicitly mark it unavailable rather than calling a local hash an independent verification. For other file types, record available trusted upstream metadata and its limitations.

## 2. Materialize and record

Hub cache snapshots often contain symlinks. Copy them to an initially empty external staging directory by dereferencing symlinks (for example `shutil.copytree(cache_snapshot, staging_path, symlinks=False)` on a trusted host); check that all expected files copied. Never change files afterward. Use this repository's script against the materialized directory, directing output **outside** the snapshot:

```sh
python src/model/create_manifest.py /secure/staging/snapshot > /secure/staging/MODEL_SHA256SUMS.txt
python src/model/local_checkpoint.py --snapshot /secure/staging/snapshot --manifest /secure/staging/MODEL_SHA256SUMS.txt --verify-only > /secure/staging/local-inventory.json
```

The inventory reports names, sizes and SHA-256 values. Fill in the provenance and verification report templates with revision, model card and license findings, upstream comparisons (including missing metadata), tool versions, transfer method, and results. The local manifest is a baseline, **not** proof of upstream origin. Make the manifest and provenance tamper-evident and deliver them to the receiver over an independently authenticated channel; transfer the materialized snapshot through a trusted channel. Never commit weights, private paths or secrets.

## 3. Import layout and required files

Suggested local staging (ignored by Git; preferably use external storage):

```
model/imports/
  snapshot/                 # complete materialized official revision
    config.json
    tokenizer_config.json
    tokenizer.json          # or vocab.json AND merges.txt
    model.safetensors       # OR model.safetensors.index.json and every indexed shard
    ...                     # all other files actually present in the official snapshot
  records/                  # trusted manifest/provenance, outside snapshot
    MODEL_SHA256SUMS.txt
    MODEL_PROVENANCE.json
    MODEL_VERIFICATION_REPORT.md
```

The list gives the loader's minimum requirements, **not a verified inventory of this upstream revision**. Include the official model card (`README.md`), license/notice files, tokenizer/special-token configuration, generation configuration and any other files actually supplied by that revision; preserve all original relative names. A sharded model requires its index and every shard referenced by its `weight_map`. Only safetensors weights are supported; the loader never falls back to pickle. All snapshot files must appear exactly once in the manifest; extra or missing files are rejected. Snapshot entries must be ordinary files/directories, not symlinks. Manifest syntax is lowercase SHA-256, two spaces, relative POSIX path, one entry per line, without backslash escaping or `.`/`..` path components. The manifest itself belongs outside the snapshot. The example placeholder in `docs/MODEL_SHA256SUMS.txt` is intentionally not a usable manifest.

## 4. Verify after transfer and load locally

First authenticate the transferred manifest and provenance against the separately delivered trusted originals. Use a private read-only directory and prevent any writer from changing files during or after verification (the loader cannot prevent a concurrent modification between hashing and loading):

```sh
python src/model/local_checkpoint.py --snapshot model/imports/snapshot --manifest model/imports/records/MODEL_SHA256SUMS.txt --verify-only
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python src/model/local_checkpoint.py --snapshot model/imports/snapshot --manifest model/imports/records/MODEL_SHA256SUMS.txt > model/imports/records/local-load-report.json
```

The load path re-verifies all files before loading, requires a Llama config and roughly 300–400 million parameters, uses `local_files_only=True`, `trust_remote_code=False`, `use_safetensors=True`, and rejects loading errors and missing/unexpected/mismatched keys. It records file sizes, hashes, model type, parameter count and tokenizer metadata. It does not prove a manifest is authentic, prove files are the specified upstream revision, or substitute for upstream license/provenance review. Validate that the config and tokenizer match the official model card and review the loader output. Record the outcome, environment, time and any exceptions in the verification report. Do not train on failure.

The earlier `src/model/foundation.py` is an online inspection prototype and does not implement the authenticated-transfer gate; use the above offline path for imported checkpoints.

## Real-model integration gate

After transfer and independent review, use [the real-model import checklist](REAL_MODEL_INTEGRATION_CHECKLIST.md) for dependency requirements, provenance-to-manifest binding, the explicitly gated offline integration test, tokenizer inspection and baseline procedure. The architecture inspection report is a template until the verified checkpoint is available. Do not run the real-model test or benchmark early.
