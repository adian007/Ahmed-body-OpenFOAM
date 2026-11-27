"""Plot force histories and a spatial-resolution comparison with Matplotlib."""
import csv

import matplotlib.pyplot as plt

from summarize import MATRIX, RESULTS, read_coefficients


def main():
    out = RESULTS / "figures"
    out.mkdir(exist_ok=True)
    fig, (history, tail) = plt.subplots(2, 1, figsize=(8, 7), layout="constrained")
    for angle, mesh in MATRIX:
        series = read_coefficients(RESULTS / f"{angle}-{mesh}" / "coefficients")
        if not series:
            continue
        drag = [values[0] for _, values in series]
        times = [time for time, _ in series]
        history.plot(times, drag, label=f"{angle}° {mesh}")
        tail.plot(times[-500:], drag[-500:])
    if history.lines:
        history.set(xlabel="SIMPLE iteration", ylabel="Drag coefficient", title="Full history")
        tail.set(xlabel="SIMPLE iteration", ylabel="Drag coefficient", title="Final averaging window")
        for axis in (history, tail):
            axis.grid(alpha=0.22)
        history.legend()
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
