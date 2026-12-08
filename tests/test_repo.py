"""BUG-3: el repo público nunca versiona archivos de caché de Python."""
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_no_hay_pyc_versionados():
    archivos = subprocess.run(
        ["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, check=True
    ).stdout.splitlines()
    cache = [a for a in archivos if a.endswith((".pyc", ".pyo")) or "__pycache__/" in a]
    assert cache == [], f"Archivos de caché versionados: {cache}"
