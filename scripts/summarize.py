"""Summarize completed study runs and compare with the reference CSV."""
import csv
from pathlib import Path
import re
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
MATRIX = ((25, "coarse"), (25, "medium"), (25, "fine"), (35, "medium"))


def read_coefficients(path):
    rows = {}
    for file in sorted(path.glob("*/coefficient.dat"), key=lambda p: float(p.parent.name)):
        columns = None
        for line in file.read_text().splitlines():
            fields = line.split()
            if fields[:2] == ["#", "Time"]:
                columns = fields[1:]
            elif fields and not line.startswith("#") and columns:
                row = dict(zip(columns, map(float, fields)))
                rows[row["Time"]] = (row["Cd"], row["Cl"])
    return sorted(rows.items())


def metric(pattern, text):
    match = re.search(pattern, text, re.MULTILINE)
    return match[1] if match else ""


def summarize(angle, mesh, references):
    run = RESULTS / f"{angle}-{mesh}"
    row = {"angle": angle, "mesh": mesh, "status": "pending"}
    mesh_log = run / "checkMesh.log"
    if mesh_log.exists():
        log = mesh_log.read_text()
        row.update(
            status="meshed" if "Mesh OK" in log else "mesh check failed",
            cells=metric(r"^\s*cells:\s*(\d+)", log),
            max_nonorthogonality=metric(r"non-orthogonality Max:\s*([\d.eE+-]+)", log),
            max_skewness=metric(r"Max skewness\s*=\s*([\d.eE+-]+)", log),
        )
    snappy_log = run / "snappyHexMesh.log"
    if snappy_log.exists():
        log = snappy_log.read_text(errors="replace")
        row["mesh_memory_kib"] = metric(r"Memory per-node = \((\d+)\)", log)
        row["layers_body_coverage_percent"] = metric(
            r"^body\s+\d+\s+\d+\s+\S+\s+\S+\s+([\d.]+)\s*$", log
        )
    yplus = sorted((run / "wallYPlus").glob("*/yPlus.dat"), key=lambda p: float(p.parent.name))
    if yplus:
        for line in yplus[-1].read_text().splitlines():
            fields = line.split()
            if len(fields) >= 5 and fields[1] == "body":
                row.update(zip(("yplus_min", "yplus_max", "yplus_mean"), fields[2:5]))
    series = read_coefficients(run / "coefficients")
    if not series:
        return row
    window = [values for _, values in series[-500:]]
    cd, cl = zip(*window)
    row.update(iterations=len(series), Cd=mean(cd), Cl=mean(cl))
    if len(cd) > 1:
        row.update(Cd_std=stdev(cd), Cl_std=stdev(cl))
    if len(series) >= 1000:
        previous = mean(values[0] for _, values in series[-1000:-500])
        if previous != 0:
            drift = 100 * abs((row["Cd"] - previous) / previous)
            row.update(Cd_window_change_percent=drift, status="Cd criterion met" if drift < 1 else "Cd criterion unmet")
    else:
        row["status"] = "fewer than 1000 iterations"
    for ref in references:
        if int(ref["angle"]) == angle:
            for key in ("Cd", "Cl"):
                if ref[key]:
                    benchmark = float(ref[key])
                    row[f"{key}_difference_{ref['reference'].split()[0]}_percent"] = 100 * (row[key] / benchmark - 1)
    return row


def main():
    with (RESULTS / "references.csv").open(newline="") as file:
        refs = list(csv.DictReader(file))
    rows = [summarize(angle, mesh, refs) for angle, mesh in MATRIX]
    columns = (
        "angle mesh status cells max_nonorthogonality max_skewness mesh_memory_kib layers_body_coverage_percent yplus_min yplus_max "
        "yplus_mean iterations Cd Cd_std Cl Cl_std Cd_window_change_percent "
        "Cd_difference_Ahmed_percent Cd_difference_Meile_percent Cl_difference_Meile_percent"
    ).split()
    with (RESULTS / "study.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, columns)
        writer.writeheader()
        writer.writerows(rows)
    display = "angle mesh status cells Cd Cd_std Cl Cl_std Cd_difference_Ahmed_percent Cd_difference_Meile_percent Cl_difference_Meile_percent".split()
    header = "| " + " | ".join(display) + " |"
    divider = "| " + " | ".join("---" for _ in display) + " |"
    body = ["| " + " | ".join(str(row.get(key, "")) for key in display) + " |" for row in rows]
    (RESULTS / "study.md").write_text("\n".join((header, divider, *body)) + "\n")


if __name__ == "__main__":
    main()
