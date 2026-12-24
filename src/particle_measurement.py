
import cv2
import os
import pandas as pd
import math

image_path = "data/images/sample.png"

if not os.path.exists(image_path):
    print("ERROR: sample.png not found!")

else:
    image = cv2.imread(image_path)

    if image is None:
        print("ERROR: Cannot read image!")

    else:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        _, binary = cv2.threshold(
            gray, 0, 255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )

        contours, _ = cv2.findContours(
            binary,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        results = []
        output = image.copy()

        particle_number = 0

        for contour in contours:

            area = cv2.contourArea(contour)

            # Ignore very small noise
            if area < 10:
                continue

            diameter = math.sqrt(4 * area / math.pi)

            particle_number += 1

            results.append({
                "Particle_ID": particle_number,
                "Area_pixels": round(area, 2),
                "Diameter_pixels": round(diameter, 2)
            })

            cv2.drawContours(
                output, [contour], -1, (0, 255, 0), 2
            )

            x, y, w, h = cv2.boundingRect(contour)

            cv2.putText(
                output,
                str(particle_number),
                (x, y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 0, 255),
                1
            )

        df = pd.DataFrame(results)

        os.makedirs("output", exist_ok=True)

        df.to_csv(
            "output/particle_measurements.csv",
            index=False
        )

        cv2.imwrite(
            "output/measured_particles.jpg",
            output
        )

        print("\nPARTICLE MEASUREMENT REPORT")
        print("---------------------------")
        print("Total particles:", particle_number)

        if particle_number > 0:
            print("Average area:", round(df["Area_pixels"].mean(), 2))
            print("Average diameter:", round(df["Diameter_pixels"].mean(), 2))

        print("\nCSV report saved successfully!")

        cv2.imshow("Measured Particles", output)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
