"""Generate all figures from the full game log."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt


def load_report() -> dict:
    path = Path("reports/internal_game_report.json")
    if not path.exists():
        print("No report found. Run the full game first: uv run python scripts/run_full_game.py")
        sys.exit(1)
    return json.loads(path.read_text())


def fig_score_by_subgame(report: dict) -> None:
    subs = report["sub_games"]
    ids = [g["sub_game_id"] for g in subs]
    cop_scores = [g["cop_score"] for g in subs]
    thief_scores = [g["thief_score"] for g in subs]

    x = range(len(ids))
    width = 0.35
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar([i - width / 2 for i in x], cop_scores, width, label="Cop", color="#2196F3")
    ax.bar([i + width / 2 for i in x], thief_scores, width, label="Thief", color="#F44336")
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"Game {i}" for i in ids])
    ax.set_ylabel("Score")
    ax.set_title("Score by Sub-Game")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig("figures/score_by_subgame.png", dpi=120)
    plt.close()
    print("Saved figures/score_by_subgame.png")


def fig_distance_over_time(report: dict) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    for g in report["sub_games"]:
        turns = g["turns"]
        dists = [t["distance"] for t in turns]
        ax.plot(range(1, len(dists) + 1), dists, label=f"Game {g['sub_game_id']}", alpha=0.8)
    ax.set_xlabel("Turn")
    ax.set_ylabel("Manhattan Distance")
    ax.set_title("Distance Between Cop and Thief Over Time")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("figures/distance_over_time.png", dpi=120)
    plt.close()
    print("Saved figures/distance_over_time.png")


def fig_game_paths(report: dict) -> None:
    game = report["sub_games"][0]
    turns = game["turns"]
    rows = game["grid_size"][0]
    cols = game["grid_size"][1]

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.set_xlim(-0.5, cols - 0.5)
    ax.set_ylim(-0.5, rows - 0.5)
    ax.set_xticks(range(cols))
    ax.set_yticks(range(rows))
    ax.grid(True, alpha=0.4)
    ax.set_title(f"Game 1 Paths (Winner: {game['winner']})")
    ax.invert_yaxis()

    cop_rows = [t["cop_pos"]["row"] for t in turns]
    cop_cols = [t["cop_pos"]["col"] for t in turns]
    thief_rows = [t["thief_pos"]["row"] for t in turns]
    thief_cols = [t["thief_pos"]["col"] for t in turns]

    ax.plot(cop_cols, cop_rows, "b-o", label="Cop", markersize=4, linewidth=1.5)
    ax.plot(thief_cols, thief_rows, "r-s", label="Thief", markersize=4, linewidth=1.5)

    init = game["initial_positions"]
    ax.plot(init["cop"]["col"], init["cop"]["row"], "b*", markersize=12, label="Cop start")
    ax.plot(init["thief"]["col"], init["thief"]["row"], "r*", markersize=12, label="Thief start")

    for b in game["barriers"]:
        rect = patches.Rectangle(
            (b["col"] - 0.5, b["row"] - 0.5), 1, 1,
            linewidth=1, edgecolor="black", facecolor="gray", alpha=0.6,
        )
        ax.add_patch(rect)

    ax.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig("figures/game_paths.png", dpi=120)
    plt.close()
    print("Saved figures/game_paths.png")


def fig_barrier_map(report: dict) -> None:
    rows = report["sub_games"][0]["grid_size"][0]
    cols = report["sub_games"][0]["grid_size"][1]
    grid = [[0] * cols for _ in range(rows)]

    for g in report["sub_games"]:
        for b in g["barriers"]:
            r, c = b["row"], b["col"]
            if 0 <= r < rows and 0 <= c < cols:
                grid[r][c] += 1

    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(grid, cmap="Blues", aspect="auto")
    plt.colorbar(im, ax=ax, label="Barrier count")
    ax.set_title("Barrier Placement Frequency Across All Sub-Games")
    ax.set_xlabel("Column")
    ax.set_ylabel("Row")
    plt.tight_layout()
    plt.savefig("figures/barrier_map.png", dpi=120)
    plt.close()
    print("Saved figures/barrier_map.png")


if __name__ == "__main__":
    Path("figures").mkdir(exist_ok=True)
    report = load_report()
    fig_score_by_subgame(report)
    fig_distance_over_time(report)
    fig_game_paths(report)
    fig_barrier_map(report)
    print("All figures generated.")
