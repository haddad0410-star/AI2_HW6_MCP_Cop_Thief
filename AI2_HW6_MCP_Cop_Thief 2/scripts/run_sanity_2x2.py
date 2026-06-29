"""Sanity check on a 2×2 grid."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import src.config_loader as cfg
from src.orchestrator import run_sanity

if __name__ == "__main__":
    cfg.set_config_path("config/config.json")
    run_sanity((2, 2), "2x2", "outputs/sanity_2x2.json")
    print("Sanity 2x2 complete.")
