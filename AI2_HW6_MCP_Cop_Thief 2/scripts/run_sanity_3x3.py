"""Sanity check on a 3×3 grid."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import src.config_loader as cfg
from src.orchestrator import run_sanity

if __name__ == "__main__":
    cfg.set_config_path("config/config.json")
    run_sanity((3, 3), "3x3", "outputs/sanity_3x3.json")
    print("Sanity 3x3 complete.")
