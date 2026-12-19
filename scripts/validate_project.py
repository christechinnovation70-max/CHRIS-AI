#!/usr/bin/env python3
"""Validate CHRIS-AI Phase 1 structure and repository policy with stdlib only."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_DIRS = (
    "configs",
    "datasets",
    "tokenizer",
    "model",
    "training",
    "inference/cpp",
    "android",
    "tests",
    "benchmarks",
    "docs",
)
CONFIGS = ("configs/model.json", "configs/training.json", "configs/mobile.json")
REQUIRED_DOCS = (
    "README.md",
    "docs/architecture.md",
    "docs/development_roadmap.md",
    "docs/dataset_policy.md",
    "docs/development_environment.md",
    "docs/model_card.md",
    "docs/resource_feasibility_report.md",
)
FORBIDDEN_DEPENDENCIES = (
    "transformers",
    "sentence-transformers",
    "huggingface-hub",
    "openai",
    "anthropic",
    "google-generativeai",
    "google-genai",
    "cohere",
    "ollama",
)
DEPENDENCY_MANIFESTS = {
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "Pipfile",
    "environment.yml",
    "environment.yaml",
    "package.json",
    "Cargo.toml",
}
IGNORE_PROBES = (
    ".env",
    "credentials.json",
    "datasets/raw/private.txt",
    "datasets/processed/corpus.jsonl",
    "checkpoints/model.ckpt",
    "model/weights/model.safetensors",
    "build/example.o",
    "android/app/build/example.apk",
    "android/.gradle/caches/example",
    "local.properties",
    "benchmarks/results/run.json",
)


def fail(message: str) -> None:
    raise ValueError(message)


def dependency_manifests() -> list[Path]:
    found: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.name in DEPENDENCY_MANIFESTS or (
            path.name.startswith("requirements") and path.suffix == ".txt"
        ):
            found.append(path)
    return found


def main() -> int:
    errors: list[str] = []

    for directory in REQUIRED_DIRS:
        if not (ROOT / directory).is_dir():
            errors.append(f"missing required directory: {directory}")

    for path in (*CONFIGS, *REQUIRED_DOCS, ".gitignore"):
        if not (ROOT / path).is_file():
            errors.append(f"missing required file: {path}")

    configs: dict[str, dict] = {}
    for path in CONFIGS:
        file_path = ROOT / path
        if not file_path.is_file():
            continue
        try:
            value = json.loads(file_path.read_text(encoding="utf-8"))
            if not isinstance(value, dict):
                raise ValueError("top-level JSON value must be an object")
            configs[path] = value
        except (json.JSONDecodeError, OSError, ValueError) as exc:
            errors.append(f"invalid JSON in {path}: {exc}")

    model = configs.get("configs/model.json", {})
    languages = model.get("languages", {})
    if languages.get("primary_supported") != ["bem", "nya"]:
        errors.append("model language scope must set primary_supported to exactly ['bem', 'nya']")
    if languages.get("supporting") != ["eng"]:
        errors.append("model language scope must set supporting to exactly ['eng']")
    excluded = languages.get("excluded", [])
    if not all(code in excluded for code in ("toi", "loz")):
        errors.append("model language scope must explicitly exclude Tonga (toi) and Lozi (loz)")
    if not any("other_zambian_languages" == item for item in excluded):
        errors.append("model language scope must exclude other Zambian languages")

    for doc in REQUIRED_DOCS:
        file_path = ROOT / doc
        if not file_path.is_file():
            continue
        body = file_path.read_text(encoding="utf-8").lower()
        for phrase in ("bemba", "nyanja", "supporting language", "tonga", "lozi"):
            if phrase not in body:
                errors.append(f"{doc} must explicitly document {phrase!r}")
    for path in ("README.md", "docs/architecture.md", "docs/model_card.md"):
        file_path = ROOT / path
        if file_path.is_file():
            body = file_path.read_text(encoding="utf-8").lower()
            for phrase in ("random initialization", "pretrained", "external ai inference apis"):
                if phrase not in body:
                    errors.append(f"{path} must state policy: {phrase!r}")

    pattern = re.compile(
        r"(?<![a-z0-9_-])(?:" + "|".join(re.escape(item) for item in FORBIDDEN_DEPENDENCIES) + r")(?![a-z0-9_-])",
        re.IGNORECASE,
    )
    for manifest in dependency_manifests():
        try:
            text = manifest.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"cannot read dependency manifest {manifest.relative_to(ROOT)}: {exc}")
            continue
        match = pattern.search(text)
        if match:
            errors.append(
                f"forbidden pretrained-model/API dependency {match.group(0)!r} in "
                f"{manifest.relative_to(ROOT)}"
            )

    try:
        ignored = subprocess.run(
            ["git", "check-ignore", "--no-index", "--stdin"],
            cwd=ROOT,
            input="\n".join(IGNORE_PROBES) + "\n",
            capture_output=True,
            text=True,
            check=False,
        )
        if ignored.returncode not in (0, 1):
            errors.append(f"git check-ignore failed: {ignored.stderr.strip()}")
        else:
            ignored_paths = set(ignored.stdout.splitlines())
            for probe in IGNORE_PROBES:
                if probe not in ignored_paths:
                    errors.append(f".gitignore does not exclude sensitive/generated path: {probe}")
    except OSError as exc:
        errors.append(f"could not run git check-ignore: {exc}")

    try:
        tracked = subprocess.run(
            ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True
        ).stdout.decode("utf-8", errors="replace").split("\0")
        sensitive = re.compile(
            r"(^|/)(\.env(?!\.example$)(?:\..*)?|credentials\.json|secrets(?:\..*)?|"
            r".*\.(?:pem|key|p12|pfx)|.*\.(?:ckpt|checkpoint|pt|pth|safetensors|onnx|tflite|gguf))$",
            re.IGNORECASE,
        )
        for path in filter(None, tracked):
            if sensitive.search(path):
                errors.append(f"sensitive or generated artifact is tracked by Git: {path}")
    except (OSError, subprocess.CalledProcessError) as exc:
        errors.append(f"could not inspect Git tracked files: {exc}")

    if errors:
        print("CHRIS-AI validation FAILED:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("CHRIS-AI validation passed.")
    print(f"Checked {len(REQUIRED_DIRS)} directories, {len(CONFIGS)} JSON configs, "
          f"{len(REQUIRED_DOCS)} documentation files, dependency guardrails, and Git ignore coverage.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
