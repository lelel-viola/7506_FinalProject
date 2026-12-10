"""Relocation must preserve source identity and reject changed data."""
import tempfile
import unittest
from pathlib import Path

from pilot20 import file_hash
from scoring_paths import resolve_data


class ScoringPathsTests(unittest.TestCase):
    def test_relocated_windows_plan_and_explicit_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / 'outputs' / 'expanded'
            data.mkdir(parents=True)
            (data / 'labels.jsonl').write_text('original')
            manifest = {'source': r'Z:\missing\data', 'source_sha256': {
                'labels.jsonl': file_hash(data / 'labels.jsonl')}}
            output = root / 'outputs' / 'final_test'
            self.assertEqual(resolve_data(manifest, output), data.resolve())
            self.assertEqual(resolve_data(manifest, output, data), data)
            (data / 'labels.jsonl').write_text('changed')
            with self.assertRaisesRegex(ValueError, 'Source changed'):
                resolve_data(manifest, output)
            with self.assertRaises(ValueError):
                resolve_data(manifest, output, root / 'missing')
