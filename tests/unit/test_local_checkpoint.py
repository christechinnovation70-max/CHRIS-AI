import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("local_checkpoint", Path(__file__).resolve().parents[2] / "src/model/local_checkpoint.py")
local = importlib.util.module_from_spec(spec)
spec.loader.exec_module(local)


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.snapshot = self.root / "snapshot"
        self.snapshot.mkdir()
        self.manifest = self.root / "SHA256SUMS"
        for name, contents in {"config.json": '{"model_type":"llama"}', "tokenizer_config.json": '{}',
                               "tokenizer.json": '{}', "model.safetensors": 'synthetic'}.items():
            (self.snapshot / name).write_text(contents)
        self.write_manifest()

    def write_manifest(self):
        files = local._snapshot_files(self.snapshot)
        self.manifest.write_text(''.join(f'{local.sha256(path)}  {name}\n' for name, path in files.items()))

    def test_valid_manifest_and_layout(self):
        report = local.verify_manifest(self.snapshot, self.manifest)
        local.check_layout(self.snapshot, report)
        self.assertEqual(report['model.safetensors']['size_bytes'], 9)
        self.assertEqual(report['model.safetensors']['sha256'], hashlib.sha256(b'synthetic').hexdigest())

    def test_modified_missing_and_extra(self):
        (self.snapshot / 'model.safetensors').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            local.verify_manifest(self.snapshot, self.manifest)
        (self.snapshot / 'model.safetensors').unlink()
        with self.assertRaisesRegex(ValueError, 'missing='):
            local.verify_manifest(self.snapshot, self.manifest)
        (self.snapshot / 'extra').write_text('x')
        with self.assertRaisesRegex(ValueError, 'extra='):
            local.verify_manifest(self.snapshot, self.manifest)

    def test_duplicate_invalid_and_traversal_paths(self):
        for line in ['f' * 64 + '  ../out\n', 'f' * 64 + '  /absolute\n',
                     'x' * 64 + '  file\n', ('f' * 64 + '  file\n') * 2,
                     'f' * 64 + '  a/./b\n']:
            with self.subTest(line=line):
                self.manifest.write_text(line)
                with self.assertRaises(ValueError):
                    local.verify_manifest(self.snapshot, self.manifest)

    def test_symlink_rejected(self):
        (self.snapshot / 'link').symlink_to(self.root / 'outside')
        with self.assertRaisesRegex(ValueError, 'symlink'):
            local.verify_manifest(self.snapshot, self.manifest)

    def test_index_requires_present_shards(self):
        (self.snapshot / 'model.safetensors.index.json').write_text(json.dumps({'weight_map': {'x': 'missing.safetensors'}}))
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'missing shards'):
            local.check_layout(self.snapshot, local.verify_manifest(self.snapshot, self.manifest))

    def test_invalid_architecture(self):
        (self.snapshot / 'config.json').write_text('{"model_type":"other"}')
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, 'model_type'):
            local.check_layout(self.snapshot, local.verify_manifest(self.snapshot, self.manifest))

    def test_verify_fails_before_import_or_load(self):
        (self.snapshot / 'model.safetensors').write_text('tampered')
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            local.load_verified(self.snapshot, self.manifest)


if __name__ == '__main__':
    unittest.main()
