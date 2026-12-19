import importlib.util
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("foundation", Path(__file__).resolve().parents[2] / "src/model/foundation.py")
foundation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(foundation)


class FakeTokenizer:
    vocab_size = 10
    special_tokens_map = {"eos_token": "</s>"}
    def __len__(self):
        return 10


class FakeModel:
    config = types.SimpleNamespace(to_dict=lambda: {"model_type": "llama"})
    def eval(self):
        pass
    def parameters(self):
        return [types.SimpleNamespace(numel=lambda: 360_000_000)]


class FoundationTests(unittest.TestCase):
    def test_revision_must_be_immutable(self):
        for revision in ("main", "A" * 40, "a" * 39, "../" + "a" * 40):
            with self.subTest(revision=revision), self.assertRaises(ValueError):
                foundation.inspect(revision, Path("unused"))

    def test_load_and_inventory_with_mocked_dependencies(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "model.safetensors").write_bytes(b"weights")
            (root / "config.json").write_text("{}")
            calls = {}
            def download(**kwargs):
                calls["download"] = kwargs
                return str(root)
            def load_tokenizer(path, **kwargs):
                calls["tokenizer"] = kwargs
                return FakeTokenizer()
            def load_model(path, **kwargs):
                calls["model"] = kwargs
                return FakeModel()
            hub = types.SimpleNamespace(snapshot_download=download)
            transformers = types.SimpleNamespace(
                AutoTokenizer=types.SimpleNamespace(from_pretrained=load_tokenizer),
                AutoModelForCausalLM=types.SimpleNamespace(from_pretrained=load_model))
            with patch.dict(sys.modules, {"huggingface_hub": hub, "transformers": transformers}):
                report = foundation.inspect("a" * 40, root / "report.json")
            self.assertEqual(report["parameter_count"], 360_000_000)
            self.assertEqual(calls["download"]["repo_id"], foundation.MODEL_ID)
            self.assertFalse(calls["model"]["trust_remote_code"])
            self.assertTrue(calls["model"]["use_safetensors"])
            self.assertTrue(calls["tokenizer"]["local_files_only"])
            self.assertEqual(len(report["sha256"]["model.safetensors"]), 64)
            self.assertEqual(json.loads((root / "report.json").read_text())["revision"], "a" * 40)

    def test_missing_weights_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            hub = types.SimpleNamespace(snapshot_download=lambda **kw: temp)
            transformers = types.SimpleNamespace(AutoTokenizer=None, AutoModelForCausalLM=None)
            with patch.dict(sys.modules, {"huggingface_hub": hub, "transformers": transformers}):
                with self.assertRaisesRegex(ValueError, "no safetensors"):
                    foundation.inspect("b" * 40, Path(temp) / "report.json")


if __name__ == "__main__":
    unittest.main()
