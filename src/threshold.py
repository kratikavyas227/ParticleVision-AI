
import cv2
import os

os.makedirs("output", exist_ok=True)

image = cv2.imread(
    "data/images/sample.png"
)

if image is None:
    raise FileNotFoundError("Image not found.")

gray = cv2.cvtColor(
    image,
    cv2.COLOR_BGR2GRAY
)

blurred = cv2.GaussianBlur(
    gray,
    (5, 5),
    0
)

threshold_value, binary = cv2.threshold(
    blurred,
    0,
    255,
    cv2.THRESH_BINARY + cv2.THRESH_OTSU
)

cv2.imwrite(
    "output/binary_particles.png",
    binary
)

print("Thresholding completed.")
print("Otsu threshold:", threshold_value)
