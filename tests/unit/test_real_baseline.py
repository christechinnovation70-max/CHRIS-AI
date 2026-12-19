import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src/model'))
spec = importlib.util.spec_from_file_location('real_baseline', ROOT / 'scripts/evaluate/real_baseline.py')
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)


class FakeTokenizer:
    def encode(self, text, add_special_tokens=False):
        return list(text)
    def decode(self, tokens, **kwargs):
        return ''.join(tokens)


class BaselinePreparationTests(unittest.TestCase):
    def test_repo_language_fixtures_empty_and_explicitly_not_assessed(self):
        for name, language in (('bemba.json', 'bem'), ('nyanja.json', 'nya')):
            examples = baseline.read_fixture(ROOT / 'evaluation/fixtures' / name, language)
            self.assertEqual(examples, [])
            self.assertEqual(baseline.token_report(FakeTokenizer(), examples)['status'], 'not_assessed')

    def test_unreviewed_and_missing_metadata_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'fixture.json'
            for item in ({'text': 'x', 'human_reviewed': False}, {'text': 'x', 'human_reviewed': True}):
                path.write_text(json.dumps({'language': 'bem', 'examples': [item]}))
                with self.assertRaises(ValueError):
                    baseline.read_fixture(path, 'bem')

    def test_tokenization_reports_roundtrip_without_quality_score(self):
        value = baseline.token_report(FakeTokenizer(), [{'id': 'test', 'category': 'unicode', 'text': 'Café!'}])
        self.assertTrue(value['examples'][0]['exact_round_trip'])
        self.assertEqual(value['status'], 'measured_not_quality_scored')
        self.assertNotIn('score', value)

    def test_run_requires_explicit_offline_gate_before_reading_files(self):
        with patch.dict('os.environ', {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, 'CHRIS_REAL_MODEL'):
                baseline.run(Path('absent'), Path('absent'), Path('absent'), Path('absent'))
        with patch.dict('os.environ', {'CHRIS_REAL_MODEL': '1'}, clear=True):
            with self.assertRaisesRegex(RuntimeError, 'OFFLINE'):
                baseline.run(Path('absent'), Path('absent'), Path('absent'), Path('absent'))

    def test_provenance_requires_attestations_and_manifest_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, manifest = Path(tmp) / 'provenance.json', Path(tmp) / 'manifest'
            manifest.write_text('synthetic manifest')
            record = {'expected_model_id': baseline.MODEL_ID, 'upstream_revision': 'a' * 40,
                      'official_model_card_reviewed': True, 'license_verified': True,
                      'transfer_verification': 'passed', 'sha256_manifest_sha256': baseline.checkpoint.sha256(manifest)}
            path.write_text(json.dumps(record))
            self.assertEqual(baseline.check_provenance(path, manifest), record)
            manifest.write_text('modified')
            with self.assertRaisesRegex(ValueError, 'manifest'):
                baseline.check_provenance(path, manifest)
            record['license_verified'] = False
            path.write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, 'review'):
                baseline.check_provenance(path, manifest)
