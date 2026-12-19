# Development environment inspection

> Historical inspection: branch, architecture and random-initialization assumptions below describe the earlier foundation, not the current hybrid specification. See [repository audit](REPOSITORY_AUDIT.md) and [architecture](architecture.md).

**Inspection date:** 2026-12-19 (UTC). These are observations from the Arena workspace at inspection time, not guarantees about another host or a future session. See [`resource_feasibility_report.md`](resource_feasibility_report.md) for the full recorded report and commands.

**Language scope:** CHRIS-AI specializes in Bemba and Nyanja only; English is a supporting language. Tonga, Lozi, and other Zambian languages are excluded.

| Component | Observed result |
|---|---|
| OS / kernel | Debian GNU/Linux 12 (bookworm); Linux `6.1.158+`; x86_64 |
| Python | Python 3.11.2 |
| Python package manager | pip 23.0.1 (`/usr/lib/python3/dist-packages/pip`) |
| C++ compiler | Debian GCC `c++` 12.2.0 |
| CMake | Not installed / `cmake` command not found |
| Git | 2.39.5 |
| RAM / swap | 3.8 GiB total; 3.6 GiB reported available; no swap |
| Workspace filesystem | 21 GiB total, 20 GiB available at inspection |
| CPU | x86_64; 2 online logical processors |
| Android SDK | `ANDROID_HOME` and `ANDROID_SDK_ROOT` unset; `adb` and `sdkmanager` not found |
| Java / Kotlin / Gradle | `java`, `javac`, `kotlinc`, and `gradle` not found |
| PyTorch | Not installed (`ModuleNotFoundError`) |
| GPU tooling | `nvidia-smi` and `rocm-smi` not found; no visible hardware-acceleration availability was established |

The full environment check is reproducible with shell commands listed in the report. Missing tools are not inferred to be installable or unavailable outside this particular workspace. No software was installed as part of Phase 1.
