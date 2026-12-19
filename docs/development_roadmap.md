# Development roadmap

Bemba and Nyanja are primary; English is a supporting language. Tonga and Lozi are excluded. Each phase requires implementation, executed tests, documentation and human review. Current Phase 1 is incomplete pending actual checkpoint inspection in an environment able to reach Hugging Face.

1. Audit and pretrained foundation integration (current).
2. Assess the original tokenizer; do not replace it without evidence and a migration plan.
3. Engineer licensed, reviewed multilingual datasets and isolated splits.
4. Implement continued pretraining and compare full tuning and LoRA experimentally.
5. Perform and evaluate language adaptation.
6. Implement supervised instruction fine-tuning using reviewed examples.
7. Measure held-out and human-reviewed evaluations against the upstream baseline.
8. Verify conversion, quantization, and C++17 inference.
9. Integrate Kotlin Android and JNI.
10. Test real ARMv7 devices and prepare a release.

No later phase is authorized or complete. No training or benchmark results exist.
