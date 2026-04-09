"""
Root conftest.py - Configuración global para pytest
Agregrega automáticamente los paths necesarios
"""

import sys
from pathlib import Path

# Get project root
project_root = Path(__file__).parent

# Add paths to sys.path
paths_to_add = [
    str(project_root),
    str(project_root / "backend"),
    str(project_root / "ml_models" / "training"),
    str(project_root / "ml_models" / "inference"),
]

for path in paths_to_add:
    if path not in sys.path:
        sys.path.insert(0, path)
