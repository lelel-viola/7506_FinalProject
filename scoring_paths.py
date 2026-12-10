"""Locate relocated experiment data without changing frozen manifests."""
from pathlib import Path

from pilot20 import file_hash


def resolve_data(manifest, output, override=None):
    """Require all frozen source hashes, including for explicit overrides."""
    if override is not None:
        candidates = [Path(override)]
    else:
        candidates = [Path(manifest['source']), Path(output).resolve().parent / 'expanded']
    errors = []
    for candidate in candidates:
        try:
            for name, digest in manifest['source_sha256'].items():
                if file_hash(candidate / name) != digest:
                    raise ValueError('Source changed: ' + name)
        except (OSError, ValueError) as exc:
            errors.append(f'{candidate}: {exc}')
        else:
            return candidate
    raise ValueError('Cannot locate data matching frozen source hashes. '
                     'Pass --data /path/to/expanded.\n' + '\n'.join(errors))
