
import pandas as pd
import matplotlib.pyplot as plt
import os

input_file = "output/particle_measurements.csv"

if not os.path.exists(input_file):
    print("ERROR: Measurement CSV not found!")
    print("Run particle_measurement.py first.")

else:
    df = pd.read_csv(input_file)

    if df.empty:
        print("ERROR: No particle measurements available.")

    else:
        diameters = df["Diameter_pixels"].dropna()

        d10 = diameters.quantile(0.10)
        d50 = diameters.quantile(0.50)
        d90 = diameters.quantile(0.90)

        print("\nPARTICLE SIZE DISTRIBUTION")
        print("--------------------------")
        print("Total particles:", len(diameters))
        print("D10:", round(d10, 2), "pixels")
        print("D50:", round(d50, 2), "pixels")
        print("D90:", round(d90, 2), "pixels")

        plt.figure(figsize=(10, 6))

        plt.hist(
            diameters,
            bins=15,
            edgecolor="black"
        )

        plt.axvline(d10, linestyle="--", label="D10")
        plt.axvline(d50, linestyle="--", label="D50")
        plt.axvline(d90, linestyle="--", label="D90")

        plt.title("Particle Size Distribution")
        plt.xlabel("Equivalent Particle Diameter (pixels)")
        plt.ylabel("Number of Particles")
        plt.legend()
        plt.grid(alpha=0.3)

        os.makedirs("output", exist_ok=True)

        plt.savefig("output/particle_size_distribution.png")
        plt.show()

        print("\nGraph saved: output/particle_size_distribution.png")
