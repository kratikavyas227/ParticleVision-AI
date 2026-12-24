# ParticleVision AI 🔬

### Intelligent Microscopy Particle Detection, Segmentation & Size Analysis

ParticleVision AI is a computer-vision research prototype designed to detect, segment, measure, and analyze particles in microscopy images.

It provides two segmentation approaches — Contour Detection and Watershed Segmentation — with an interactive Streamlit dashboard for image analysis and measurement visualization.

> **Project status:** Prototype using classical computer vision techniques with OpenCV. It does not currently use a trained deep-learning model.

---

## 🚀 Features

- Upload microscopy images for analysis.
- Detect particles using contour-based segmentation.
- Separate touching particles using watershed segmentation.
- Apply Otsu or manual thresholding.
- Adjust minimum particle area and segmentation parameters.
- Measure particle area and equivalent circular diameter.
- Calculate circularity and aspect ratio.
- Calculate particle size distribution (D10, D50, D90).
- Visualize segmentation results and measurements.
- Export particle measurements as CSV.
- Download annotated images and PDF reports.
- Optional pixel-to-unit calibration.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| OpenCV | Image processing and segmentation |
| NumPy | Numerical operations |
| Pandas | Data processing |
| Streamlit | Interactive dashboard |
| Plotly | Interactive visualizations |
| Matplotlib | Statistical plots |
| ReportLab | PDF report generation |

## 📁 Project Structure

```text
ParticleVision-AI/
│
├── dashboard/
│   └── app.py
│
├── src/
│   ├── create_sample_image.py
│   ├── processing.py
│   ├── contour_detection.py
│   ├── watershed_detection.py
│   ├── image_viewer.py
│   ├── threshold.py
│   ├── particle_measurement.py
│   ├── size_distribution.py
│   └── generate_report.py
│
├── data/
│   └── images/
│
├── output/
├── reports/
├── models/
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ParticleVision-AI.git
cd ParticleVision-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate it

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## ▶️ Run the Dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser.

## 🧪 Segmentation Methods

### 1. Contour Detection

Uses thresholding and contour extraction to identify particle boundaries. Best suited to images with reasonably separated particles.

### 2. Watershed Segmentation

Uses distance transformation and marker-based watershed segmentation to help separate touching particles.

## 📊 Particle Measurements

| Parameter | Description |
|---|---|
| Area | Number of pixels enclosed by the particle boundary |
| Equivalent Diameter | Diameter of a circle with equivalent particle area |
| Circularity | Measure of how closely a particle resembles a circle |
| Aspect Ratio | Ratio of particle bounding dimensions |
| D10 | 10th percentile of measured particle diameters |
| D50 | Median particle diameter |
| D90 | 90th percentile of measured particle diameters |

**Note:** D10, D50 and D90 are calculated from the measured particle diameters and are number-based percentiles.

## 📏 Calibration

Physical measurements require a verified microscope scale calibration.

The pixel-to-unit conversion should be based on a known scale-bar length and its measured pixel length. Without calibration, measurements are reported in pixels.

## 📷 Sample Data

The project can generate a synthetic sample microscopy-style image for testing:

```bash
python src/create_sample_image.py
```

Synthetic images are for software testing and should not be presented as experimental microscopy data.

## ⚠️ Limitations

- Segmentation accuracy depends on image quality and parameter selection.
- Watershed may over-segment or under-segment touching particles.
- The current implementation uses classical computer vision rather than a trained AI model.
- Physical measurements require verified image calibration.
- Results require validation against manually annotated microscopy images before scientific or industrial use.

## 🔮 Future Improvements

- Deep-learning-based particle segmentation.
- Automatic scale-bar detection.
- Validation against manually annotated datasets.
- Improved handling of overlapping particles.
- More advanced particle morphology analysis.
- Batch processing of microscopy datasets.

## 👨‍💻 Project Purpose

Developed as a computational materials engineering and computer-vision project exploring automated microscopy image analysis.

**GitHub:** https://github.com/kratikavyas227/ParticleVision-AI

---

*ParticleVision AI — From Microscopy Images to Quantitative Particle Analysis.*
