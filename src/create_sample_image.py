
import cv2
import numpy as np
import random
import os

random.seed(42)
np.random.seed(42)

os.makedirs("data/images", exist_ok=True)

height, width = 768, 1024

# Textured grayscale background
noise = np.random.normal(0, 5, (height, width))
image = np.clip(38 + noise, 0, 255).astype(np.uint8)

# Add soft background variation
image = cv2.GaussianBlur(image, (5, 5), 1)

# Draw particles with different sizes
particles = [
    (100, 100, 38), (230, 100, 25),
    (360, 120, 45), (510, 110, 32),
    (660, 120, 50), (820, 100, 28),
    (930, 160, 42),
    (120, 300, 30), (250, 290, 45),
    (390, 310, 24), (530, 290, 40),
    (700, 300, 32), (870, 310, 48),
    (130, 490, 45), (290, 480, 28),
    (450, 500, 50), (610, 480, 30),
    (790, 500, 42), (930, 520, 25),
    # Deliberately touching particles for watershed tests
    (300, 650, 38), (360, 650, 38),
    (700, 650, 35), (755, 650, 36),
    (900, 650, 28), (940, 650, 28)
]

for x, y, radius in particles:
    # Soft outer boundary
    cv2.circle(image, (x, y), radius + 3, 100, -1)
    cv2.circle(image, (x, y), radius, 165, -1)

    # Add texture inside each particle
    for _ in range(radius * 2):
        px = random.randint(max(0, x-radius), min(width-1, x+radius))
        py = random.randint(max(0, y-radius), min(height-1, y+radius))

        if (px-x)**2 + (py-y)**2 < radius**2:
            cv2.circle(
                image, (px, py), 2,
                random.randint(125, 220), -1
            )

# Add a few small particles
for _ in range(35):
    x = random.randint(15, width-15)
    y = random.randint(15, height-15)
    r = random.randint(6, 14)
    cv2.circle(image, (x, y), r, 180, -1)

image = cv2.GaussianBlur(image, (3, 3), 0.6)

output = "data/images/sample.png"
cv2.imwrite(output, image)

print("Sample image created:", output)
print("Image dimensions:", width, "x", height)
print("Synthetic test image, not experimental data.")
