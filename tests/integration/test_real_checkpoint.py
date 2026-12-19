"""Opt-in only; requires a separately authenticated real checkpoint and records."""
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src/model"))
sys.path.insert(0, str(ROOT / "scripts/evaluate"))
import local_checkpoint
import real_baseline


@unittest.skipUnless(os.environ.get("CHRIS_REAL_MODEL") == "1", "real verified checkpoint not explicitly enabled")
class RealCheckpointTests(unittest.TestCase):
    def test_verified_offline_checkpoint_loads(self):
        self.assertEqual(os.environ.get("HF_HUB_OFFLINE"), "1")
        self.assertEqual(os.environ.get("TRANSFORMERS_OFFLINE"), "1")
        for key in ("CHRIS_SNAPSHOT", "CHRIS_MANIFEST", "CHRIS_PROVENANCE"):
            self.assertTrue(os.environ.get(key), f"missing {key}")
        snapshot = Path(os.environ["CHRIS_SNAPSHOT"])
        manifest = Path(os.environ["CHRIS_MANIFEST"])
        real_baseline.check_provenance(Path(os.environ["CHRIS_PROVENANCE"]), manifest)
        result = local_checkpoint.load_verified(snapshot, manifest)
        self.assertEqual(result["model_type"], "llama")
        self.assertGreaterEqual(result["parameter_count"], local_checkpoint.MIN_PARAMS)
        self.assertLessEqual(result["parameter_count"], local_checkpoint.MAX_PARAMS)
        self.assertGreater(result["tokenizer_length"], 0)
