"""Upload sample files to an existing volume and preserve their paths."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', required=True)
    parser.add_argument('--catalog', default='workspace')
    parser.add_argument('--schema', required=True)
    parser.add_argument('--group_id', choices=('input', 'formats', 'pipeline'), required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-z][a-z0-9_]*', args.catalog) or not re.fullmatch(r'course_ingestion(?:_[a-z0-9_]+)?', args.schema):
        parser.error('Use a named catalog and a dedicated course_ingestion[_suffix] schema.')
    root = Path(__file__).resolve().parents[1] / 'data'
    manifest = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    files = [item for item in manifest if item['file'].startswith(args.group_id + '/')]
    for item in files:
        local = root / item['file']
        if digest(local) != item['sha256']:
            raise SystemExit(f"Local file differs from the manifest: {item['file']}")

    prefix = f'dbfs:/Volumes/{args.catalog}/{args.schema}/landing/'
    folders = sorted({str(Path(item['file']).parent) for item in files})
    for folder in folders:
        subprocess.run(['databricks', 'fs', 'mkdir', prefix + folder, '--profile', args.profile], check=True)

    with tempfile.TemporaryDirectory(prefix='course-ingestion-') as tmp:
        for item in files:
            remote = prefix + item['file']
            local = root / item['file']
            upload = subprocess.run(['databricks', 'fs', 'cp', str(local), remote, '--profile', args.profile],
                                    text=True, capture_output=True)
            if upload.returncode:
                copy = Path(tmp) / 'sample'
                download = subprocess.run(['databricks', 'fs', 'cp', remote, str(copy), '--profile', args.profile],
                                          text=True, capture_output=True)
                if download.returncode or not copy.exists():
                    raise SystemExit(f'Upload failed for {remote}: {upload.stderr.strip()}')
                if digest(copy) != item['sha256']:
                    raise SystemExit(f'Remote file differs. Preserve the original: {remote}')
                copy.unlink()
                print(f'Already uploaded, hash verified: {item["file"]}')
            else:
                print(f'Uploaded: {item["file"]}')


if __name__ == '__main__':
    main()
