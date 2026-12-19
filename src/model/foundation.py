"""Reproducible, read-only inspection of the upstream SmolLM2 checkpoint."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

MODEL_ID = "HuggingFaceTB/SmolLM2-360M"


def inspect(revision: str, output: Path, cache_dir: str | None = None) -> dict:
    # Require a commit, not a mutable branch/tag. Never execute repository code.
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("revision must be a full 40-character lowercase commit SHA")
    from huggingface_hub import snapshot_download
    from transformers import AutoModelForCausalLM, AutoTokenizer

    directory = Path(snapshot_download(repo_id=MODEL_ID, revision=revision, cache_dir=cache_dir,
                                        allow_patterns=["*.json", "*.safetensors", "*.model", "*.txt", "*.md", "*.jinja"]))
    weight_files = sorted(directory.glob("*.safetensors"))
    if not weight_files:
        raise ValueError("checkpoint contains no safetensors weights")
    def digest(path: Path) -> str:
        sha = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                sha.update(block)
        return sha.hexdigest()
    files = {str(path.relative_to(directory)): digest(path) for path in sorted(directory.rglob("*")) if path.is_file()}
    tokenizer = AutoTokenizer.from_pretrained(directory, local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(directory, local_files_only=True, trust_remote_code=False,
                                                 use_safetensors=True, low_cpu_mem_usage=False)
    model.eval()
    config = model.config.to_dict()
    if config.get("model_type") != "llama":
        raise ValueError(f"unexpected model architecture: {config.get('model_type')!r}")
    count = sum(p.numel() for p in model.parameters())
    if not 300_000_000 <= count <= 400_000_000:
        raise ValueError(f"unexpected parameter count: {count}")
    report = {"source": MODEL_ID, "revision": revision, "parameter_count": count,
              "model_config": config, "tokenizer": {"class": type(tokenizer).__name__,
              "vocab_size": tokenizer.vocab_size, "length": len(tokenizer),
              "special_tokens": tokenizer.special_tokens_map}, "sha256": files,
              "integrity_note": "Local SHA-256 inventory only; compare with independently trusted hashes to verify provenance.",
              "license_note": "Inspect upstream model card and license at this exact revision before use."}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True, help="full immutable upstream commit SHA")
    parser.add_argument("--output", type=Path, required=True, help="path for inspection report")
    parser.add_argument("--cache-dir", help="external checkpoint cache directory")
    args = parser.parse_args()
    report = inspect(args.revision, args.output, args.cache_dir)
    print(f"Inspected {report['source']} at {report['revision']}: {report['parameter_count']} parameters")


if __name__ == "__main__":
    main()
