# Real SmolLM2-360M import checklist

**Not completed:** the official revision, license, model card, weights, tokenizer and hashes have not been obtained or checked here. No real model architecture, inference or language measurements exist. The import requires all gates below, not just a passing hash check. See [MODEL_ACQUISITION.md](MODEL_ACQUISITION.md) for the authorized acquisition and transfer process.

## Authorized acquisition environment

- [ ] A trusted operator has permission to access `huggingface.co` and the official download/storage endpoints observed from the Hub; no network restrictions are bypassed. DNS, correct system time, working CA trust, and TLS certificate verification are required. Configure only an organization-authorized proxy if needed; do not turn verification off.
- [ ] Official API request uses `HuggingFaceTB/SmolLM2-360M` without credentials (`token=False`), records public/gated status, and resolves an immutable full commit SHA. Retrieve all files with `snapshot_download` at that exact SHA, without credentials and with TLS verification. Confirm each download succeeds.
- [ ] Review the official model card, license and notices at that revision; verify whether Apache-2.0 applies and preserve required attribution. Do not assume the expected license is verified.
- [ ] Review trusted upstream file metadata and compare available SHA-256 hashes; explicitly list files where upstream SHA-256 is unavailable. Record provenance, file names, sizes, local hashes, upstream comparison, tool versions and license findings.
- [ ] Materialize cached symlinks into regular files; transfer snapshot via a trusted channel and authenticate the manifest and provenance separately. Verify file coverage and hashes after transfer. Store snapshots on private, read-only storage; do not commit weights, secrets or dataset material. Protect against changes during verification/loading.

## Required import files and dependencies

- [ ] Bring the **complete** official revision, preserving all relative names. The offline verifier requires `config.json`, `tokenizer_config.json`, and either `tokenizer.json` or both `vocab.json` and `merges.txt`. It requires `model.safetensors`, or `model.safetensors.index.json` plus every referenced safetensors shard. Include the official model card, license/notices, special-token and generation configuration, and all other files actually present in the revision; names and exact upstream inventory have not been verified yet.
- [ ] Bring the independently authenticated SHA-256 manifest **outside** the snapshot and reviewed provenance. Manifest syntax and directory layout are in [MODEL_ACQUISITION.md](MODEL_ACQUISITION.md). The documentation placeholder is intentionally invalid as a real manifest.
- [ ] Use Linux/Python 3.11 and `requirements-foundation.txt`: torch 2.5.1, transformers 4.46.3, huggingface-hub 0.26.5, safetensors 0.4.5. These are direct pins, not a complete transitive lock. Resolve and record a platform-specific lock and test the actual checkpoint. The baseline uses Python's standard-library `resource` module; report host and versions. Provision enough disk and RAM for the checkpoint plus CPU model loading and inference; actual requirements remain unmeasured.
- [ ] Fill `MODEL_PROVENANCE.json` with the exact revision, card/license review, `transfer_verification: "passed"`, and `sha256_manifest_sha256` (the SHA-256 of the authenticated manifest file). The program checks these fields but cannot validate the truth or authenticity of the records; reviewers must do that independently.

## Verification and optional real-model test

- [ ] Run the existing verifier in `--verify-only` mode and confirm full file coverage and hashes match the independently authenticated manifest. Check the actual upstream identity separately; hashes alone do not prove the source.
- [ ] Explicitly opt into the real-model test only once all above gates pass. The test rechecks the manifest, layout, model load, parameter count and tokenizer. With `CHRIS_REAL_MODEL` unset the test skips; with it set, missing inputs fail. Set offline flags and paths to the reviewed artifacts:

```sh
export CHRIS_REAL_MODEL=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export CHRIS_SNAPSHOT=/secure/import/snapshot
export CHRIS_MANIFEST=/secure/import/records/MODEL_SHA256SUMS.txt
export CHRIS_PROVENANCE=/secure/import/records/MODEL_PROVENANCE.json
python -m unittest discover -s tests/integration -p 'test_real_checkpoint.py' -v
```

- [ ] Record the output and compare actual config, parameter count, model card and tokenizer details in [ARCHITECTURE_INSPECTION.md](ARCHITECTURE_INSPECTION.md). Do not start training on failure.
- [ ] After successful verification, run the baseline **offline**, to a new file outside the snapshot, for example:

```sh
python scripts/evaluate/real_baseline.py --snapshot "$CHRIS_SNAPSHOT" \
  --manifest "$CHRIS_MANIFEST" --provenance "$CHRIS_PROVENANCE" \
  --output /secure/import/records/baseline-report.json
```

This uses a fixed English prompt, CPU greedy generation, one warm-up and three timed repetitions by default; records per-run timing, token counts, process peak RSS and environment; and measures tokenization on synthetic mechanics examples and any reviewed fixtures. Peak RSS is whole-process, including verification and both loads, not per-inference peak. Host results are not Android results. Output includes model configuration and may expose environment details; review before sharing. It never evaluates correctness, safety, translation or language quality. No results exist until executed.

## Fixture review and release gates

- [ ] Populate [evaluation fixtures](../evaluation/fixtures/README.md) with rights-cleared, competent-human-reviewed Bemba and Nyanja examples, isolated from future training and reviewed for privacy. Until then both languages report `not_assessed`.
- [ ] Keep actual outputs and integrity records outside Git as appropriate. Do not label token counts or round trips as language quality; language capability needs held-out human-reviewed evaluations. Record limitations and require human review before any later phase.
