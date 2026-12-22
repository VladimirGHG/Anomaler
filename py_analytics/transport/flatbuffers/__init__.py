import sys
from pathlib import Path


_generated_root = Path(__file__).resolve().parents[2] / "serialization" / "generated" / "python"
if str(_generated_root) not in sys.path:
    sys.path.insert(0, str(_generated_root))
