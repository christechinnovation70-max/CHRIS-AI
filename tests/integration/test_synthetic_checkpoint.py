"""Real offline loading with a tiny synthetic model, not SmolLM2 weights."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("local_checkpoint", Path(__file__).resolve().parents[2] / "src/model/local_checkpoint.py")
local = importlib.util.module_from_spec(spec)
spec.loader.exec_module(local)

try:
    import torch
    from tokenizers import Tokenizer
    from tokenizers.models import WordLevel
    from transformers import LlamaConfig, LlamaForCausalLM, PreTrainedTokenizerFast
    DEPS = True
except ImportError:
    DEPS = False


@unittest.skipUnless(DEPS, "install requirements-foundation.txt for actual synthetic model load")
class SyntheticCheckpointTests(unittest.TestCase):
    def test_offline_safetensors_model_and_tokenizer_load(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            snapshot = root / 'snapshot'
            snapshot.mkdir()
            tokenizer = Tokenizer(WordLevel({'<unk>': 0, '<s>': 1, '</s>': 2, 'hello': 3}, unk_token='<unk>'))
            PreTrainedTokenizerFast(tokenizer_object=tokenizer, unk_token='<unk>', bos_token='<s>', eos_token='</s>').save_pretrained(snapshot)
            torch.manual_seed(1)
            model = LlamaForCausalLM(LlamaConfig(vocab_size=4, hidden_size=16, intermediate_size=32,
                num_hidden_layers=1, num_attention_heads=2, num_key_value_heads=2, max_position_embeddings=32))
            model.save_pretrained(snapshot, safe_serialization=True)
            manifest = root / 'SHA256SUMS'
            manifest.write_text(''.join(f'{local.sha256(path)}  {name}\n' for name, path in local._snapshot_files(snapshot).items()))
            # Only the synthetic test lowers the production 300M parameter gate.
            with patch.object(local, 'MIN_PARAMS', 1), patch.object(local, 'MAX_PARAMS', 100_000):
                result = local.load_verified(snapshot, manifest)
            self.assertEqual(result['model_type'], 'llama')
            self.assertGreater(result['parameter_count'], 0)
            self.assertIn('model.safetensors', result['files'])
            (snapshot / 'model.safetensors').write_bytes(b'tampered')
            with self.assertRaisesRegex(ValueError, 'mismatch'):
                local.load_verified(snapshot, manifest)
            # Matching a newly generated manifest does not turn invalid weights into a valid checkpoint.
            manifest.write_text(''.join(f'{local.sha256(path)}  {name}\n' for name, path in local._snapshot_files(snapshot).items()))
            with self.assertRaises(Exception):
                local.load_verified(snapshot, manifest)
