"""Cau hinh chung cho pytest: dua thu muc src vao duong dan import."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
