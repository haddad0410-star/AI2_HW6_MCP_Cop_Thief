"""Run the full 6-subgame cop-vs-thief game via the orchestrator."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.orchestrator import run_orchestrated_game

if __name__ == "__main__":
    paths = run_orchestrated_game()
    print("\nOutput files:")
    for k, v in paths.items():
        print(f"  {k}: {v}")
