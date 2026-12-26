"""Enforce the dependency rule: ``domain/`` must never import Peewee.

The check runs domain imports in a fresh subprocess so that other test
modules (which legitimately import Peewee) cannot pollute ``sys.modules``
and cause a false positive.
"""

import os
import subprocess
import sys
from pathlib import Path

_SRC_DIR = str(Path(__file__).resolve().parents[2] / "src")
_ENV = dict(os.environ, PYTHONPATH=_SRC_DIR)

_CODE = (
    "import sys\n"
    "import domain\n"
    "import domain.errors\n"
    "import domain.models\n"
    "import domain.repositories\n"
    "import domain.repositories.base\n"
    "import domain.repositories.model_repository\n"
    "assert 'peewee' not in sys.modules, 'peewee leaked into domain import'\n"
)


def test_domain_imports_no_peewee():
    """Importing domain (and submodules) must not load Peewee."""
    result = subprocess.run(
        [sys.executable, "-c", _CODE],
        capture_output=True,
        text=True,
        env=_ENV,
    )
    assert result.returncode == 0, result.stderr or result.stdout
