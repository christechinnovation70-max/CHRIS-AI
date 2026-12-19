"""Prepare an offline baseline report only for an externally verified snapshot.

This program performs no training and assigns no language-quality scores.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import resource
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "model"))
import local_checkpoint as checkpoint  # noqa: E402

MODEL_ID = "HuggingFaceTB/SmolLM2-360M"


def check_provenance(path: Path, manifest: Path) -> dict:
    """Check reviewed records are present, not that their attestations are true."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("expected_model_id") != MODEL_ID:
        raise ValueError("provenance model identifier does not match")
    if not re.fullmatch(r"[0-9a-f]{40}", str(data.get("upstream_revision", ""))):
        raise ValueError("provenance needs the full immutable upstream revision")
    if (data.get("official_model_card_reviewed") is not True or
            data.get("license_verified") is not True or
            data.get("transfer_verification") != "passed"):
        raise ValueError("model card, license and transfer review must be recorded as passed")
    digest = checkpoint.sha256(manifest)
    if data.get("sha256_manifest_sha256") != digest:
        raise ValueError("provenance does not bind the supplied manifest SHA-256")
    return data


def read_fixture(path: Path, language: str) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("language") != language or not isinstance(data.get("examples"), list):
        raise ValueError(f"invalid {language} fixture")
    examples = data["examples"]
    for example in examples:
        if not isinstance(example, dict) or example.get("human_reviewed") is not True:
            raise ValueError("fixtures must contain only human-reviewed examples")
        for key in ("id", "text", "source", "license", "reviewer", "category"):
            if not isinstance(example.get(key), str) or not example[key].strip():
                raise ValueError(f"fixture example missing {key}")
    return examples


def token_report(tokenizer, examples: list[dict]) -> dict:
    if not examples:
        return {"status": "not_assessed", "reason": "no human-reviewed examples"}
    results = []
    for example in examples:
        text = example["text"]
        tokens = tokenizer.encode(text, add_special_tokens=False)
        decoded = tokenizer.decode(tokens, skip_special_tokens=False, clean_up_tokenization_spaces=False)
        # Whitespace words are a coarse reproducible proxy, not linguistic segmentation.
        words = len(text.split())
        results.append({"id": example["id"], "category": example["category"],
                        "token_count": len(tokens), "whitespace_word_count": words,
                        "tokens_per_whitespace_word": len(tokens) / words if words else None,
                        "exact_round_trip": decoded == text})
    return {"status": "measured_not_quality_scored", "examples": results}


def run(snapshot: Path, manifest: Path, provenance: Path, fixtures: Path,
        repeats: int = 3, max_new_tokens: int = 16) -> dict:
    if os.environ.get("CHRIS_REAL_MODEL") != "1":
        raise RuntimeError("set CHRIS_REAL_MODEL=1 only after trusted acquisition and review")
    if os.environ.get("HF_HUB_OFFLINE") != "1" or os.environ.get("TRANSFORMERS_OFFLINE") != "1":
        raise RuntimeError("set HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1")
    if repeats < 1 or not 1 <= max_new_tokens <= 128:
        raise ValueError("invalid benchmark settings")
    provenance_data = check_provenance(provenance, manifest)
    # Verify before parsing tokenization fixtures and before importing transformers.
    verified = checkpoint.load_verified(snapshot, manifest)
    import torch
    import transformers
    from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer

    # Reload for measurement only after the existing full verifier succeeded. The
    # snapshot must remain read-only throughout verification and loading.
    tokenizer = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False)
    config = AutoConfig.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False)
    started = time.perf_counter()
    model, info = AutoModelForCausalLM.from_pretrained(
        snapshot, local_files_only=True, trust_remote_code=False, use_safetensors=True,
        low_cpu_mem_usage=False, output_loading_info=True)
    load_seconds = time.perf_counter() - started
    for key in ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs"):
        if info.get(key):
            raise ValueError(f"checkpoint loading reported {key}: {info[key]}")
    model.eval()
    synthetic = [
        {"id": "english", "text": "Hello, world!", "category": "punctuation"},
        {"id": "unicode", "text": "Café — naïve…", "category": "unicode"},
        {"id": "apostrophes", "text": "It's John’s book.", "category": "apostrophes"},
        {"id": "long", "text": "internationalization" * 4, "category": "long_word"},
    ]
    tokenizer_reports = {"synthetic_mechanics_not_language_evaluation": token_report(tokenizer, synthetic)}
    for language, filename in (("bem", "bemba.json"), ("nya", "nyanja.json")):
        tokenizer_reports[language] = token_report(tokenizer, read_fixture(fixtures / filename, language))

    prompt = "Hello."
    inputs = tokenizer(prompt, return_tensors="pt", return_token_type_ids=False)
    input_count = int(inputs["input_ids"].shape[-1])
    timings, generated_counts = [], []
    with torch.inference_mode():
        # One unmeasured warm-up, then timed CPU-only greedy generation.
        model.generate(**inputs, do_sample=False, max_new_tokens=max_new_tokens,
                       pad_token_id=tokenizer.eos_token_id)
        for _ in range(repeats):
            start = time.perf_counter()
            output = model.generate(**inputs, do_sample=False, max_new_tokens=max_new_tokens,
                                    pad_token_id=tokenizer.eos_token_id)
            timings.append(time.perf_counter() - start)
            generated_counts.append(int(output.shape[-1]) - input_count)
    return {
        "status": "measured_real_checkpoint", "source": MODEL_ID,
        "revision": provenance_data["upstream_revision"],
        "manifest_sha256": checkpoint.sha256(manifest),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {"python": platform.python_version(), "platform": platform.platform(),
                        "processor": platform.processor(), "torch": torch.__version__,
                        "transformers": transformers.__version__, "device": "cpu"},
        "architecture": {"config": config.to_dict(), "parameter_count": verified["parameter_count"],
                         "checkpoint_bytes": sum(v["size_bytes"] for v in verified["files"].values())},
        "tokenizer": {"class": type(tokenizer).__name__, "vocab_size": tokenizer.vocab_size,
                      "length": len(tokenizer), "special_tokens": tokenizer.special_tokens_map,
                      "assessments": tokenizer_reports},
        "benchmark": {"prompt": prompt, "input_tokens": input_count, "device": "cpu",
                      "do_sample": False, "warmup_runs": 1, "repeats": repeats,
                      "max_new_tokens": max_new_tokens, "model_load_seconds": load_seconds,
                      "generation_seconds": timings, "generated_token_counts": generated_counts,
                      "tokens_per_second": [n / t if t else None for n, t in zip(generated_counts, timings)],
                      "process_peak_rss_raw": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                      "peak_rss_units": "KiB on Linux; bytes on macOS; platform-dependent elsewhere",
                      "peak_rss_scope": "whole process including verification, both loads, and warmup"},
        "limitations": ["No language quality, translation, factuality or safety score measured.",
                        "Manifest authenticity and upstream identity require independent human verification.",
                        "This CPU benchmark does not establish Android or ARMv7 performance."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--provenance", required=True, type=Path)
    parser.add_argument("--fixtures", type=Path, default=ROOT / "evaluation" / "fixtures")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--max-new-tokens", type=int, default=16)
    args = parser.parse_args()
    # Keep generated reports outside the immutable, manifest-covered snapshot.
    if (args.output.resolve().is_relative_to(args.snapshot.resolve()) or
            args.output.resolve() in (args.manifest.resolve(), args.provenance.resolve())):
        parser.error("output must be outside snapshot and distinct from manifest and provenance")
    report = run(args.snapshot, args.manifest, args.provenance, args.fixtures,
                 args.repeats, args.max_new_tokens)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, ensure_ascii=False, indent=2, default=str) + "\n")
    print(f"Wrote baseline report: {args.output}")


if __name__ == "__main__":
    main()
