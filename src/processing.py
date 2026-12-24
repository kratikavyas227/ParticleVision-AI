
import cv2
import numpy as np
import pandas as pd
import math


def preprocess_image(image, polarity="Bright particles",
                     threshold_method="Otsu",
                     manual_threshold=127):

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    blurred = cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )

    if polarity == "Bright particles":
        threshold_type = cv2.THRESH_BINARY
    else:
        threshold_type = cv2.THRESH_BINARY_INV

    if threshold_method == "Otsu":

        _, binary = cv2.threshold(
            blurred,
            0,
            255,
            threshold_type + cv2.THRESH_OTSU
        )

    else:

        _, binary = cv2.threshold(
            blurred,
            manual_threshold,
            255,
            threshold_type
        )

    kernel = np.ones((3, 3), np.uint8)

    cleaned = cv2.morphologyEx(
        binary,
        cv2.MORPH_OPEN,
        kernel,
        iterations=1
    )

    return gray, cleaned


def measure_contour(contour):

    area = cv2.contourArea(contour)

    perimeter = cv2.arcLength(
        contour,
        True
    )

    if area <= 0 or perimeter <= 0:
        return None

    diameter = math.sqrt(
        4 * area / math.pi
    )

    circularity = (
        4 * math.pi * area /
        (perimeter ** 2)
    )

    rect = cv2.minAreaRect(contour)

    width, height = rect[1]

    if min(width, height) > 0:
        aspect_ratio = max(width, height) / min(width, height)
    else:
        aspect_ratio = 0

    return {
        "area": area,
        "diameter": diameter,
        "circularity": min(circularity, 1.0),
        "aspect_ratio": aspect_ratio
    }


def analyze_particles(
    image,
    method="Contour Detection",
    polarity="Bright particles",
    threshold_method="Otsu",
    manual_threshold=127,
    min_area=30,
    distance_ratio=0.40
):

    gray, binary = preprocess_image(
        image,
        polarity,
        threshold_method,
        manual_threshold
    )

    annotated = image.copy()
    records = []

    if method == "Contour Detection":

        contours, _ = cv2.findContours(
            binary,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        selected_contours = [
            c for c in contours
            if cv2.contourArea(c) >= min_area
        ]

    else:

        # Watershed background
        kernel = np.ones((3, 3), np.uint8)

        sure_background = cv2.dilate(
            binary,
            kernel,
            iterations=3
        )

        # Distance transform
        distance = cv2.distanceTransform(
            binary,
            cv2.DIST_L2,
            5
        )

        maximum = distance.max()

        if maximum == 0:
            selected_contours = []
        else:

            _, sure_foreground = cv2.threshold(
                distance,
                distance_ratio * maximum,
                255,
                0
            )

            sure_foreground = np.uint8(
                sure_foreground
            )

            unknown = cv2.subtract(
                sure_background,
                sure_foreground
            )

            _, markers = cv2.connectedComponents(
                sure_foreground
            )

            markers = markers + 1
            markers[unknown == 255] = 0

            markers = cv2.watershed(
                image.copy(),
                markers
            )

            selected_contours = []

            for label in np.unique(markers):

                if label <= 1:
                    continue

                region = np.zeros(
                    gray.shape,
                    dtype=np.uint8
                )

                region[markers == label] = 255

                contours, _ = cv2.findContours(
                    region,
                    cv2.RETR_EXTERNAL,
                    cv2.CHAIN_APPROX_SIMPLE
                )

                if contours:
                    contour = max(
                        contours,
                        key=cv2.contourArea
                    )

                    if cv2.contourArea(contour) >= min_area:
                        selected_contours.append(contour)

    # Measurements and annotations
    for index, contour in enumerate(selected_contours):

        result = measure_contour(contour)

        if result is None:
            continue

        records.append(result)

        cv2.drawContours(
            annotated,
            [contour],
            -1,
            (0, 255, 80),
            2
        )

        moments = cv2.moments(contour)

        if moments["m00"] != 0:

            cx = int(moments["m10"] / moments["m00"])
            cy = int(moments["m01"] / moments["m00"])

            cv2.putText(
                annotated,
                str(len(records)),
                (cx, cy),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 0, 255),
                2
            )

    df = pd.DataFrame(records)

    return binary, annotated, df
