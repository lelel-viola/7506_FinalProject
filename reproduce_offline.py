"""Verify saved scores in a temporary directory; no API calls or result overwrite."""
import json
from pathlib import Path
import shutil
import tempfile

from score_dev_experiments import score
from score_final_test import score_final


def main():
    root = Path(__file__).resolve().parent
    data = root / 'outputs' / 'expanded'
    for name in ('dev50', 'final_test'):
        source = root / 'outputs' / name
        with tempfile.TemporaryDirectory(prefix='7506_score_') as tmp:
            output = Path(tmp)
            for filename in ('manifest.json', 'requests.jsonl', 'references.jsonl'):
                shutil.copy2(source / filename, output / filename)
            # Copy responses so this also works where symlinks are unavailable.
            shutil.copytree(source / 'responses', output / 'responses')
            if name == 'dev50':
                score(output, data=data)
            else:
                score_final(output, data=data)
            for filename in ('scores.json', 'paired_bootstrap.json', 'failures.json',
                             'baseline_predictions.json'):
                expected = json.loads((source / filename).read_text(encoding='utf-8'))
                actual = json.loads((output / filename).read_text(encoding='utf-8'))
                if actual != expected:
                    raise ValueError(f'{name}/{filename}: differs from saved result')
            expected_rows = [json.loads(line) for line in
                             (source / 'case_errors.jsonl').read_text(encoding='utf-8').splitlines()]
            actual_rows = [json.loads(line) for line in
                           (output / 'case_errors.jsonl').read_text(encoding='utf-8').splitlines()]
            if actual_rows != expected_rows:
                raise ValueError(f'{name}: per-case results differ')
            print(f'PASS {name}: all five result files match saved results')
    print('Offline reproduction passed. No API calls; saved results unchanged.')


if __name__ == '__main__':
    main()
