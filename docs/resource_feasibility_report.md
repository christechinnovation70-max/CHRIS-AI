# Phase 1 resource and feasibility report

> Historical inspection: branch, architecture and random-initialization assumptions below describe the earlier foundation, not the current hybrid specification. See [repository audit](REPOSITORY_AUDIT.md) and [architecture](architecture.md).

**Inspection date:** 2026-12-19 (UTC)
**Repository:** `christechinnovation70-max/CHRIS-AI` (GitHub reports `isPrivate: false`, default branch `main`)
**Scope:** read-only environment/repository inspection plus Phase 1 scaffolding. No training was run and no software was installed.

**Language scope:** CHRIS-AI specializes in Bemba and Nyanja only; English is a supporting language. Tonga, Lozi, and other Zambian languages are excluded.

## Verified repository facts

- The initial checkout contains one useful file, `README.md` (`# CHRIS-AI`), and one visible commit: `74edf4a` (`Initial commit`). The checkout is shallow/grafted at this commit.
- At inspection, the active Arena branch was `arena/6ff98380-chris-ai`, based on `74edf4a`; it is not named `development`.
- The local and remote refs show only `main`; `git ls-remote --heads origin` returned only `refs/heads/main`. There is no visible `development` branch to target at this time.
- No existing project configurations, workflows, source code, tests, or documentation beyond the one-line README were present.
- GitHub API/CLI reported the repository public and default branch `main`.

## Environment facts observed

| Check | Observed output / result |
|---|---|
| `uname -a` | `Linux e2b.local 6.1.158+ #1 SMP PREEMPT_DYNAMIC Mon May 11 18:48:24 UTC 2026 x86_64 GNU/Linux` |
| `/etc/os-release` | Debian GNU/Linux 12 (bookworm), `VERSION_ID="12"` |
| `python3 --version` | `Python 3.11.2` |
| `python3 -m pip --version` | `pip 23.0.1 from /usr/lib/python3/dist-packages/pip (python 3.11)` |
| `c++ --version` | `c++ (Debian 12.2.0-14+deb12u1) 12.2.0` |
| `cmake --version` | `cmake: command not found` |
| `git --version` | `git version 2.39.5` |
| `free -h` | 3.8 GiB total, 3.7 GiB free, 3.6 GiB available, 0 swap |
| `df -h .` | `/dev/root`, 21G total, 813M used, 20G available, 4% used |
| `getconf _NPROCESSORS_ONLN` / `uname -m` | `2` / `x86_64` |
| Android variables/tools | `ANDROID_HOME` and `ANDROID_SDK_ROOT` empty; `adb` and `sdkmanager` not found |
| Java/Kotlin/Gradle | `java`, `javac`, `kotlinc`, `gradle` not found; version commands report command not found |
| PyTorch probe | `ModuleNotFoundError: No module named 'torch'` |
| GPU tools | `nvidia-smi` and `rocm-smi` not found. No GPU/accelerator is visible through these checks; this does not prove what hardware may exist outside the container. |

### Commands executed for inspection

```sh
git status --short --branch
git branch --show-current
git log --oneline --decorate -8
git ls-files
ls -la
uname -a
cat /etc/os-release
python3 --version
python3 -m pip --version
command -v pip pip3 uv conda
c++ --version
cmake --version
git --version
free -h
df -h .
getconf _NPROCESSORS_ONLN
uname -m
printf '%s\n' "$ANDROID_HOME" "$ANDROID_SDK_ROOT"
command -v adb sdkmanager java javac kotlinc gradle
java -version
kotlinc -version
gradle --version
python3 -c 'import torch; print(torch.__version__); print(torch.cuda.is_available())'
command -v nvidia-smi rocm-smi
nvidia-smi
gh repo view --json nameWithOwner,isPrivate,defaultBranchRef,url,description
git ls-remote --heads origin
```

Some commands intentionally reported missing tools; these are inspection results, not successful installations. The checkout path and branch state may be Arena-specific.

## Limitations and implications

- This workspace is an x86_64 Debian container, not ARMv7. It cannot validate ARMv7 ABI compatibility, Android packaging, JNI, device memory, thermal behavior, or latency.
- CMake, Android SDK, Java, Kotlin, Gradle, PyTorch, and visible GPU tooling are absent. Native/mobile compilation and training cannot be verified here without provisioning a separate toolchain.
- Two logical CPUs, approximately 3.8 GiB RAM, and 20 GiB available workspace storage are insufficient evidence for a useful full training run; actual feasibility depends on corpus, sequence length, implementation, precision, and hardware. No training should run in this environment based on this report.
- A public repository requires special care not to commit restricted corpora, personally identifying data, credentials, or generated model artifacts.

## ARMv7 compatibility considerations (engineering assessment)

These are recommendations, not test results. `armeabi-v7a` is a 32-bit ARM ABI with tighter address-space and memory constraints than modern 64-bit devices. Select a portable C++17 toolchain and Android NDK version, verify required CPU features instead of assuming optional NEON support, and test both ABI packaging and runtime on representative physical devices. Profile peak resident memory, model loading, context/cache use, latency, battery/thermal effects, and numerical parity. A 512 MiB budget in `configs/mobile.json` is an unverified planning ceiling, not a measured safe budget. Model format, quantization, and threading are open design decisions.

## Training infrastructure requirements (planning assessment)

Training is intended for suitable external compute, not the inspected Arena container. Before training, determine corpus size/rights, model definition and parameter count, token throughput target, precision, sequence length, batch strategy, checkpoint frequency, storage/egress, evaluation workload, and budget. Provision a reproducible Python environment with an explicitly selected framework and accelerator, enough accelerator memory for model/optimizer activations, fast durable checkpoint storage, monitoring, and secure dataset access. Establish seed/revision/data-manifest capture, recovery tests, and an evaluation plan. No hardware type, cost, training duration, or achievable quality is asserted here.

## Initial architecture feasibility

A decoder-only Transformer is technically plausible as a project direction, but feasibility is **not demonstrated**. The provisional 16k vocabulary, 512 context, width 512, 8 heads, 8 layers, and roughly 35M parameter target are experimental values. The parameter estimate is only approximate and depends on details not yet chosen, notably feed-forward width, embedding tying, biases, and tokenizer vocabulary. Evaluate candidate sizes through explicit parameter accounting, dataset-scale analysis, small controlled experiments on approved external resources, and mobile profiling. Do not interpret the configuration as an authorization or recommendation to train.

## Recommended next steps

1. Confirm project governance, scope, language/community consultation, and rights review.
2. Review this foundation/configuration and approve or revise experimental assumptions.
3. Await explicit approval before Phase 2 tokenizer implementation.
4. Design dataset sourcing, consent/licensing, data manifests, privacy controls, and evaluation splits before model training.
5. Separately provision/document a reproducible training environment and a compatible Android/NDK toolchain.
6. Finalize model parameter accounting, C++ model format, quantization, and ARMv7 hardware test plan before implementation.

## Verified facts vs. assumptions

All OS/tool versions, resource readings, git refs, and GitHub repository metadata above were directly queried in this workspace. Proposed training resources, mobile budget, ARMv7 risks, architecture feasibility, and future steps are engineering assessments or assumptions; none are hardware benchmarks or validated model results.
