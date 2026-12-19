"""Fail-closed manifest verification and offline loading of a local checkpoint.

A verified manifest must arrive separately through a trusted channel. Hashes only
prove equality with that manifest; they do not authenticate its origin.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

MODEL_ID = "HuggingFaceTB/SmolLM2-360M"
MIN_PARAMS, MAX_PARAMS = 300_000_000, 400_000_000
LINE = re.compile(r"^([0-9a-f]{64})  (.+)$")


def _relative_name(name: str) -> str:
    # Strict portable subset of sha256sum format; no backslash escape syntax.
    p = PurePosixPath(name)
    if (not name or name.startswith("/") or "\\" in name or "\n" in name
            or "\r" in name or any(part in ("", ".", "..") for part in name.split("/"))
            or p.as_posix() != name):
        raise ValueError(f"unsafe manifest path: {name!r}")
    return name


def read_manifest(manifest: Path) -> dict[str, str]:
    entries = {}
    for line_no, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
        match = LINE.fullmatch(line)
        if not match:
            raise ValueError(f"invalid SHA-256 manifest line {line_no}")
        digest, name = match.groups()
        _relative_name(name)
        if name in entries:
            raise ValueError(f"duplicate manifest entry: {name}")
        entries[name] = digest
    if not entries:
        raise ValueError("manifest is empty")
    return entries


def _snapshot_files(snapshot: Path) -> dict[str, Path]:
    if snapshot.is_symlink() or not snapshot.is_dir():
        raise ValueError("snapshot must be a real directory, not a symlink")
    found = {}
    def visit(directory: Path) -> None:
        for path in sorted(directory.iterdir()):
            name = _relative_name(path.relative_to(snapshot).as_posix())
            if path.is_symlink():
                raise ValueError(f"snapshot symlink is not allowed: {name}")
            if path.is_dir():
                visit(path)
            elif path.is_file():
                found[name] = path
            else:
                raise ValueError(f"snapshot contains a non-regular file: {name}")
    visit(snapshot)
    return found


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_manifest(snapshot: Path, manifest: Path) -> dict[str, dict]:
    """Require exact file coverage, then compare each file with the trusted manifest."""
    entries = read_manifest(manifest)
    files = _snapshot_files(snapshot)
    missing, extra = sorted(entries.keys() - files.keys()), sorted(files.keys() - entries.keys())
    if missing or extra:
        raise ValueError(f"snapshot file set differs from manifest; missing={missing}, extra={extra}")
    report = {}
    for name, path in files.items():
        digest = sha256(path)
        if digest != entries[name]:
            raise ValueError(f"SHA-256 mismatch: {name}")
        report[name] = {"sha256": digest, "size_bytes": path.stat().st_size}
    return report


def check_layout(snapshot: Path, files: dict[str, dict]) -> None:
    for name in ("config.json", "tokenizer_config.json"):
        if name not in files:
            raise ValueError(f"required checkpoint file missing: {name}")
    if not ("tokenizer.json" in files or {"vocab.json", "merges.txt"} <= files.keys()):
        raise ValueError("missing tokenizer.json or vocab.json and merges.txt")
    weights = {name for name in files if name.endswith(".safetensors")}
    if not weights:
        raise ValueError("missing safetensors weights")
    index_name = "model.safetensors.index.json"
    if index_name in files:
        index = json.loads((snapshot / index_name).read_text(encoding="utf-8"))
        mapping = index.get("weight_map")
        if not isinstance(mapping, dict) or not mapping:
            raise ValueError("invalid safetensors weight index")
        shards = set()
        for name in mapping.values():
            if not isinstance(name, str):
                raise ValueError("invalid shard name")
            shards.add(_relative_name(name))
        if not shards <= weights:
            raise ValueError("safetensors index references missing shards")
    elif "model.safetensors" not in weights:
        raise ValueError("missing model.safetensors or safetensors index")
    config = json.loads((snapshot / "config.json").read_text(encoding="utf-8"))
    if config.get("model_type") != "llama":
        raise ValueError("unexpected model_type; expected llama")


def load_verified(snapshot: Path, manifest: Path) -> dict:
    """Verify all files before loading; never download or execute custom model code."""
    files = verify_manifest(snapshot, manifest)
    check_layout(snapshot, files)
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False)
    model, info = AutoModelForCausalLM.from_pretrained(
        snapshot, local_files_only=True, trust_remote_code=False,
        use_safetensors=True, low_cpu_mem_usage=False, output_loading_info=True)
    for key in ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs"):
        if info.get(key):
            raise ValueError(f"checkpoint loading reported {key}: {info[key]}")
    model.eval()
    count = sum(p.numel() for p in model.parameters())
    if not MIN_PARAMS <= count <= MAX_PARAMS:
        raise ValueError(f"unexpected parameter count: {count}")
    return {"expected_source": MODEL_ID, "parameter_count": count,
            "model_type": model.config.model_type, "tokenizer_class": type(tokenizer).__name__,
            "tokenizer_length": len(tokenizer), "files": files,
            "note": "Manifest equality is not independent proof of upstream provenance."}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path, help="trusted sha256sum-format manifest outside snapshot")
    parser.add_argument("--verify-only", action="store_true", help="check manifest and layout without model dependencies")
    args = parser.parse_args()
    if args.verify_only:
        files = verify_manifest(args.snapshot, args.manifest)
        check_layout(args.snapshot, files)
        result = {"status": "manifest_and_layout_match", "files": files}
    else:
        result = load_verified(args.snapshot, args.manifest)
        result["status"] = "loaded"
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
