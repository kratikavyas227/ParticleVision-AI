
import os
import sys
import io
import cv2
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "src")
    )
)

from processing import analyze_particles

st.set_page_config(
    page_title="ParticleVision AI",
    page_icon="🔬",
    layout="wide"
)


# ---------------- PROFESSIONAL DESIGN ----------------

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #081426;
    color: #FFFFFF;
}

/* Sidebar background */
[data-testid="stSidebar"] {
    background-color: #14243B !important;
}

/* Sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div {
    color: #F1F5F9;
}

/* Sidebar headings */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #42D9F5 !important;
}

/* Input boxes */
[data-testid="stSidebar"] input {
    background-color: #263B55 !important;
    color: #FFFFFF !important;
    border: 1px solid #48BFE3 !important;
}

/* Select boxes */
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #263B55 !important;
    color: #FFFFFF !important;
    border-color: #48BFE3 !important;
}

/* Radio buttons and checkboxes */
[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [data-testid="stCheckbox"] label {
    color: #FFFFFF !important;
}

/* Slider text */
[data-testid="stSidebar"] [data-testid="stSlider"] {
    color: #FFFFFF !important;
}

/* Slider track */
[data-testid="stSidebar"] [data-testid="stSlider"] div {
    color: #FFFFFF;
}

/* File uploader */
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    background-color: #203650;
    border: 1px solid #42D9F5;
    border-radius: 10px;
    padding: 10px;
}

/* Main headings */
h1, h2, h3 {
    color: #42D9F5 !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #142B46;
    border: 1px solid #2879A5;
    padding: 18px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    color: #42D9F5 !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #0879DF, #06B6D4);
    color: #FFFFFF !important;
    border: none;
    border-radius: 9px;
    font-weight: bold;
    padding: 10px;
}

/* Download buttons */
.stDownloadButton > button {
    background-color: #0879DF;
    color: #FFFFFF !important;
    border-radius: 9px;
}

/* Dataframe */
[data-testid="stDataFrame"] {
    background-color: #142B46;
}

/* General captions */
.stCaption {
    color: #CBD5E1 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.title("Analysis Controls")

uploaded = st.sidebar.file_uploader(
    "Upload microscopy image",
    type=["png", "jpg", "jpeg", "tif", "tiff"]
)

method = st.sidebar.radio(
    "Segmentation method",
    ["Contour Detection", "Watershed Segmentation"]
)

polarity = st.sidebar.radio(
    "Particle appearance",
    ["Bright particles", "Dark particles"]
)

threshold_method = st.sidebar.radio(
    "Threshold method",
    ["Otsu", "Manual"]
)

manual_threshold = st.sidebar.slider(
    "Manual threshold",
    0, 255, 127
)

min_area = st.sidebar.number_input(
    "Minimum particle area (px²)",
    min_value=1,
    value=30
)

distance_ratio = st.sidebar.slider(
    "Watershed distance ratio",
    0.10, 0.90, 0.40, 0.05
)

st.sidebar.markdown("---")
st.sidebar.subheader("Microscope calibration")

calibrate = st.sidebar.checkbox(
    "Enable verified calibration",
    value=False
)

scale_length = st.sidebar.number_input(
    "Scale bar length (µm)",
    min_value=0.001,
    value=100.0
)

scale_pixels = st.sidebar.number_input(
    "Scale bar pixels",
    min_value=1.0,
    value=200.0
)

# ---------------- MAIN ----------------

if uploaded is None:

    st.info(
        "Upload an image to start particle analysis."
    )

    st.subheader("Project capabilities")

    a, b, c = st.columns(3)

    a.info("Image preprocessing and thresholding")
    b.info("Contour and watershed segmentation")
    c.info("Particle measurement and statistical analysis")

else:

    file_bytes = np.frombuffer(
        uploaded.getvalue(),
        dtype=np.uint8
    )

    image = cv2.imdecode(
        file_bytes,
        cv2.IMREAD_COLOR
    )

    if image is None:

        st.error("Unable to decode uploaded image.")

    else:

        st.subheader("Original Microscopy Image")

        st.image(
            cv2.cvtColor(image, cv2.COLOR_BGR2RGB),
            use_container_width=True
        )

        if st.button(
            "▶ RUN PARTICLE ANALYSIS",
            use_container_width=True
        ):

            with st.spinner("Analyzing particles..."):

                binary, annotated, df = analyze_particles(
                    image=image,
                    method=method,
                    polarity=polarity,
                    threshold_method=threshold_method,
                    manual_threshold=manual_threshold,
                    min_area=min_area,
                    distance_ratio=distance_ratio
                )

            if df.empty:

                st.warning(
                    "No particles found. Try changing "
                    "threshold, polarity or minimum area."
                )

            else:

                # Physical calibration
                if calibrate:

                    microns_per_pixel = (
                        scale_length / scale_pixels
                    )

                    df["diameter_um"] = (
                        df["diameter"] * microns_per_pixel
                    )

                    diameter_column = "diameter_um"
                    unit = "µm"

                else:

                    diameter_column = "diameter"
                    unit = "pixels"

                diameters = df[diameter_column]

                d10 = diameters.quantile(.10)
                d50 = diameters.quantile(.50)
                d90 = diameters.quantile(.90)

                # Save outputs
                os.makedirs("output", exist_ok=True)

                display_df = df.copy()

                display_df.insert(
                    0,
                    "particle_id",
                    range(1, len(df)+1)
                )

                display_df.to_csv(
                    "output/particle_measurements.csv",
                    index=False
                )

                cv2.imwrite(
                    "output/measured_particles.png",
                    annotated
                )

                # METRICS
                st.markdown("## Analysis Results")

                m1, m2, m3, m4 = st.columns(4)

                m1.metric(
                    "Particles detected",
                    len(df)
                )

                m2.metric(
                    "Average diameter",
                    f"{diameters.mean():.2f} {unit}"
                )

                m3.metric(
                    "D50",
                    f"{d50:.2f} {unit}"
                )

                m4.metric(
                    "D90",
                    f"{d90:.2f} {unit}"
                )

                # IMAGE RESULTS
                st.markdown("## Image Processing Results")

                c1, c2 = st.columns(2)

                c1.image(
                    binary,
                    caption="Binary segmentation",
                    use_container_width=True
                )

                c2.image(
                    cv2.cvtColor(
                        annotated,
                        cv2.COLOR_BGR2RGB
                    ),
                    caption="Detected particles",
                    use_container_width=True
                )

                # SIZE DISTRIBUTION
                st.markdown("## Particle Size Distribution")

                fig = px.histogram(
                    df,
                    x=diameter_column,
                    nbins=20,
                    title="Particle Diameter Distribution"
                )

                for value, name in [
                    (d10, "D10"),
                    (d50, "D50"),
                    (d90, "D90")
                ]:

                    fig.add_vline(
                        x=float(value),
                        line_dash="dash",
                        annotation_text=name
                    )

                fig.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="#10213a",
                    plot_bgcolor="#10213a",
                    xaxis_title=f"Diameter ({unit})",
                    yaxis_title="Particle count"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                # SHAPE ANALYSIS
                st.markdown("## Particle Shape Analysis")

                c1, c2 = st.columns(2)

                fig1 = px.histogram(
                    df,
                    x="circularity",
                    nbins=15,
                    title="Circularity Distribution"
                )

                fig1.update_layout(
                    template="plotly_dark"
                )

                c1.plotly_chart(
                    fig1,
                    use_container_width=True
                )

                fig2 = px.histogram(
                    df,
                    x="aspect_ratio",
                    nbins=15,
                    title="Aspect Ratio Distribution"
                )

                fig2.update_layout(
                    template="plotly_dark"
                )

                c2.plotly_chart(
                    fig2,
                    use_container_width=True
                )

                # TABLE
                st.markdown("## Particle Measurement Table")

                st.dataframe(
                    display_df.round(3),
                    use_container_width=True
                )

                # CSV DOWNLOAD
                st.markdown("## Export Results")

                csv_data = display_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "⬇ Download CSV",
                    data=csv_data,
                    file_name="ParticleVision_Measurements.csv",
                    mime="text/csv"
                )

                # IMAGE DOWNLOAD
                success, encoded = cv2.imencode(
                    ".png",
                    annotated
                )

                if success:

                    st.download_button(
                        "⬇ Download Annotated Image",
                        data=encoded.tobytes(),
                        file_name="ParticleVision_Annotated.png",
                        mime="image/png"
                    )

                # PDF DOWNLOAD
                try:

                    from reportlab.lib import colors
                    from reportlab.lib.pagesizes import A4
                    from reportlab.lib.styles import getSampleStyleSheet
                    from reportlab.lib.units import mm
                    from reportlab.platypus import (
                        SimpleDocTemplate,
                        Paragraph,
                        Spacer,
                        Table,
                        TableStyle
                    )

                    buffer = io.BytesIO()

                    doc = SimpleDocTemplate(
                        buffer,
                        pagesize=A4
                    )

                    styles = getSampleStyleSheet()

                    report = [
                        Paragraph(
                            "ParticleVision AI Report",
                            styles["Title"]
                        ),
                        Spacer(1, 20)
                    ]

                    data = [
                        ["Metric", "Value"],
                        ["Particle count", str(len(df))],
                        ["Mean diameter", f"{diameters.mean():.3f} {unit}"],
                        ["Minimum diameter", f"{diameters.min():.3f} {unit}"],
                        ["Maximum diameter", f"{diameters.max():.3f} {unit}"],
                        ["D10", f"{d10:.3f} {unit}"],
                        ["D50", f"{d50:.3f} {unit}"],
                        ["D90", f"{d90:.3f} {unit}"]
                    ]

                    table = Table(
                        data,
                        colWidths=[75*mm, 75*mm]
                    )

                    table.setStyle(TableStyle([
                        ("BACKGROUND", (0, 0), (-1, 0),
                         colors.HexColor("#12304A")),
                        ("TEXTCOLOR", (0, 0), (-1, 0),
                         colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.5,
                         colors.grey),
                        ("PADDING", (0, 0), (-1, -1), 8)
                    ]))

                    report.append(table)

                    report.append(Spacer(1, 20))

                    report.append(
                        Paragraph(
                            "Measurements are derived from "
                            "segmented image regions. Physical "
                            "units require verified calibration.",
                            styles["BodyText"]
                        )
                    )

                    doc.build(report)

                    buffer.seek(0)

                    st.download_button(
                        "⬇ Download PDF Report",
                        data=buffer.getvalue(),
                        file_name="ParticleVision_Report.pdf",
                        mime="application/pdf"
                    )

                except ImportError:

                    st.warning(
                        "Install reportlab to enable PDF export."
                    )

                st.success(
                    "Particle analysis completed successfully."
                )

                st.caption(
                    "Research prototype. Review segmentation "
                    "and validate measurements before scientific use."
                )
