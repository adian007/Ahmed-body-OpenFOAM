"""Plot force histories and a spatial-resolution comparison with Matplotlib."""
from pathlib import Path
import csv

import matplotlib.pyplot as plt

from summarize import MATRIX, RESULTS, read_coefficients


def main():
    out = RESULTS / "figures"
    out.mkdir(exist_ok=True)
    fig, ax = plt.subplots(layout="constrained")
    for angle, mesh in MATRIX:
        series = read_coefficients(RESULTS / f"{angle}-{mesh}" / "coefficients")
        if series:
            ax.plot([t for t, _ in series], [v[0] for _, v in series], label=f"{angle}° {mesh}")
    if ax.lines:
        ax.set(xlabel="SIMPLE iteration", ylabel="Drag coefficient")
        ax.legend()
        fig.savefig(out / "cd-history.png", dpi=180)
    plt.close(fig)

    with (RESULTS / "study.csv").open(newline="") as file:
        rows = [r for r in csv.DictReader(file) if r["angle"] == "25" and r["cells"] and r["Cd"]]
    if len(rows) >= 2:
        rows.sort(key=lambda r: int(r["cells"]))
        fig, ax = plt.subplots(layout="constrained")
        ax.plot([int(r["cells"]) ** (-1 / 3) for r in rows], [float(r["Cd"]) for r in rows], "o-")
        for r in rows:
            ax.annotate(r["mesh"], (int(r["cells"]) ** (-1 / 3), float(r["Cd"])), xytext=(5, 6), textcoords="offset points")
        ax.set(xlabel="Relative cell size (N^(-1/3))", ylabel="Mean drag coefficient")
        fig.savefig(out / "mesh-convergence.png", dpi=180)


if __name__ == "__main__":
    main()
