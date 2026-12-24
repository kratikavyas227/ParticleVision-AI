
import os
import pandas as pd
import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image
)

os.makedirs("output", exist_ok=True)

CSV = "output/particle_measurements.csv"
PDF = "output/ParticleVision_Report.pdf"
GRAPH = "output/report_distribution.png"
ANNOTATED = "output/measured_particles.png"

if not os.path.exists(CSV):
    raise FileNotFoundError(
        "Run particle_measurement.py first."
    )

df = pd.read_csv(CSV)

diameters = pd.to_numeric(
    df["diameter"],
    errors="coerce"
).dropna()

diameters = diameters[diameters > 0]

if diameters.empty:
    raise ValueError("No valid diameters.")

d10 = diameters.quantile(.10)
d50 = diameters.quantile(.50)
d90 = diameters.quantile(.90)

plt.figure(figsize=(8, 4))

plt.hist(
    diameters,
    bins=20,
    edgecolor="black"
)

plt.title("Particle Size Distribution")
plt.xlabel("Diameter (pixels)")
plt.ylabel("Count")
plt.tight_layout()
plt.savefig(GRAPH, dpi=180)
plt.close()

doc = SimpleDocTemplate(
    PDF,
    pagesize=A4,
    rightMargin=18*mm,
    leftMargin=18*mm
)

styles = getSampleStyleSheet()
story = []

story.append(
    Paragraph(
        "ParticleVision AI",
        styles["Title"]
    )
)

story.append(
    Paragraph(
        "Particle Detection and Measurement Report",
        styles["Heading2"]
    )
)

story.append(Spacer(1, 15))

summary = [
    ["Metric", "Value"],
    ["Total particles", str(len(diameters))],
    ["Mean diameter", f"{diameters.mean():.3f} px"],
    ["Minimum diameter", f"{diameters.min():.3f} px"],
    ["Maximum diameter", f"{diameters.max():.3f} px"],
    ["D10", f"{d10:.3f} px"],
    ["D50", f"{d50:.3f} px"],
    ["D90", f"{d90:.3f} px"]
]

table = Table(
    summary,
    colWidths=[75*mm, 75*mm]
)

table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0),
     colors.HexColor("#12304A")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("PADDING", (0, 0), (-1, -1), 8)
]))

story.append(table)
story.append(Spacer(1, 20))

story.append(
    Paragraph(
        "Particle Size Distribution",
        styles["Heading2"]
    )
)

story.append(
    Image(
        GRAPH,
        width=165*mm,
        height=85*mm
    )
)

if os.path.exists(ANNOTATED):

    story.append(
        Paragraph(
            "Detected Particle Image",
            styles["Heading2"]
        )
    )

    story.append(
        Image(
            ANNOTATED,
            width=165*mm,
            height=100*mm,
            kind="proportional"
        )
    )

story.append(Spacer(1, 12))

story.append(
    Paragraph(
        "Method: Particle area is measured from segmented "
        "regions. Equivalent circular diameter is calculated "
        "as D = 2 × sqrt(A / pi). D10, D50 and D90 are "
        "the corresponding diameter percentiles.",
        styles["BodyText"]
    )
)

story.append(Spacer(1, 10))

story.append(
    Paragraph(
        "Limitations: Segmentation errors and overlapping "
        "particles can affect results. Measurements are "
        "reported in pixels. Verified microscope calibration "
        "is required for physical units.",
        styles["BodyText"]
    )
)

doc.build(story)

print("PDF report created:", PDF)
