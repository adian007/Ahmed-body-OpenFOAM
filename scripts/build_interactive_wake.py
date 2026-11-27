"""Build a standalone interactive Plotly document from exported wake samples."""
import argparse
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def build(samples, output):
    fig = make_subplots(
        rows=1, cols=2, specs=[[{"type": "scene"}, {"type": "scene"}]],
        subplot_titles=("25° rear slant", "35° rear slant"), horizontal_spacing=0.06,
    )
    with np.load(samples) as data:
        for col, angle in enumerate((25, 35), 1):
            xyz = data[f"xyz_{angle}"].astype("float32")
            deficit = data[f"deficit_{angle}"].astype("float32")
            fig.add_trace(go.Scatter3d(
                x=xyz[:, 0], y=xyz[:, 1], z=xyz[:, 2], mode="markers",
                marker={"size": 2.0, "opacity": 0.55, "color": deficit, "coloraxis": "coloraxis"},
                hovertemplate="Behind base %{x:.3f} m<br>Span %{y:.3f} m<br>"
                              "Height %{z:.3f} m<br>Speed deficit %{marker.color:.1f} m/s<extra></extra>",
                showlegend=False,
            ), row=1, col=col)

    fig.update_scenes(
        xaxis={"title": "Behind base (m)", "range": [0, 1.4]},
        yaxis={"title": "Spanwise (m)", "range": [-0.46, 0.46]},
        zaxis={"title": "Height (m)", "range": [0, 0.60]},
        aspectmode="manual", aspectratio={"x": 1.4, "y": 0.92, "z": 0.60},
        camera={"eye": {"x": 1.1, "y": -1.75, "z": 0.9}},
        dragmode="orbit",
    )
    fig.update_layout(
        coloraxis={"colorscale": "Viridis", "cmin": 2, "cmax": 40,
                   "colorbar": {"title": {"text": "Speed deficit<br>(m/s)"}, "len": 0.75}},
        margin={"l": 0, "r": 16, "b": 0, "t": 40},
        paper_bgcolor="#ffffff", font={"family": "system-ui, sans-serif", "color": "#183046"},
    )
    chart = fig.to_html(
        full_html=False, include_plotlyjs=True, div_id="wake-chart",
        default_height="100%", config={"responsive": True, "scrollZoom": True, "displaylogo": False},
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ahmed body wake | Interactive 3D comparison</title>
<style>
body { margin: 0; color: #183046; background: white; font-family: system-ui, sans-serif; }
main { max-width: 1440px; margin: auto; padding: 24px; }
h1 { font-size: clamp(1.55rem, 3vw, 2.25rem); margin: 0 0 8px; }
p { max-width: 75ch; margin: 8px 0; line-height: 1.45; }
a { color: #145a83; }
.plot-scroll { overflow-x: auto; }
.plot { min-width: 720px; height: clamp(480px, 70vh, 800px); }
@media (max-width: 760px) { main { padding: 16px; } }
</style>
</head>
<body>
<main>
<h1>Ahmed body wake in 3D</h1>
<p>Drag either wake to rotate. Scroll or pinch to zoom. The toolbar resets the view or saves a snapshot.</p>
<p>Each dot shows a point where the final simulated flow is at least 2 m/s slower than the 40 m/s inlet. Both medium-grid cases use the same axes and speed-deficit color scale.</p>
<div class="plot-scroll"><div class="plot">"""
        + chart
        + """</div></div>
<p><a href="https://github.com/adian007/Ahmed-body-OpenFOAM#readme">Study and data</a></p>
</main>
</body>
</html>
""", encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.samples, args.output)
