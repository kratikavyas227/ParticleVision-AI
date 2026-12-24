import cv2
import os

image_path = "data/images/sample.png"

if not os.path.exists(image_path):
    print("Image not found!")
    print("Please put sample.png inside data/images/")
else:
    image = cv2.imread(image_path)

    if image is None:
        print("Unable to read image")
    else:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        print("IMAGE LOADED SUCCESSFULLY")
        print("Original dimensions:", image.shape)
        print("Grayscale dimensions:", gray.shape)

        cv2.imshow("Original Microscope Image", image)
        cv2.imshow("Grayscale Image", gray)

        cv2.waitKey(0)
        cv2.destroyAllWindows()