import json
import os
import shutil
from pathlib import Path

LEGACY = Path('/tmp/rule30-family-seam-drat-trim/drat-trim')
TOOLCHAIN = Path(__file__).resolve().parents[1] / 'family-seam' / 'toolchain.json'


def drat_trim() -> str:
    """Checker path: $RULE30_DRAT_TRIM, then the documented /tmp build, then PATH."""
    for candidate in (os.environ.get('RULE30_DRAT_TRIM'), LEGACY, shutil.which('drat-trim')):
        if candidate and Path(candidate).is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    pinned = json.loads(TOOLCHAIN.read_text())['drat_trim']
    build = LEGACY.parent
    raise FileNotFoundError(
        'drat-trim not found: set RULE30_DRAT_TRIM to a built checker, put drat-trim on PATH, '
        'or build the pinned revision:\n'
        f'  git clone {pinned["repository"]}.git {build}\n'
        f'  git -C {build} checkout {pinned["commit"]}\n'
        f'  make -C {build} drat-trim')
