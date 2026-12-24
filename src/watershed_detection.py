
import cv2
import os
import sys

sys.path.append(
    os.path.dirname(os.path.abspath(__file__))
)

from processing import analyze_particles

IMAGE_PATH = "data/images/sample.png"

os.makedirs("output", exist_ok=True)

image = cv2.imread(IMAGE_PATH)

if image is None:
    raise FileNotFoundError(IMAGE_PATH)

binary, annotated, df = analyze_particles(
    image,
    method="Watershed Segmentation",
    polarity="Bright particles",
    threshold_method="Otsu",
    min_area=30,
    distance_ratio=0.40
)

cv2.imwrite(
    "output/watershed_mask.png",
    binary
)

cv2.imwrite(
    "output/watershed_detection.png",
    annotated
)

df.to_csv(
    "output/watershed_measurements.csv",
    index=False
)

print("Watershed segmentation completed.")
print("Particles detected:", len(df))
print(df.head())
