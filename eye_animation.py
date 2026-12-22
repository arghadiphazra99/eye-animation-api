import cv2
import numpy as np
import math
import random

# =============== SETTINGS ===============

INPUT_IMAGE = "input.jpg.jpeg"
OUTPUT_VIDEO = "eye_animation.mp4"

WIDTH = 1080
HEIGHT = 1920
FPS = 30
DURATION = 12

ZOOM_START = 1.0
ZOOM_END = 1.16

WATERMARK = "@ARGHADIP"

# =============== LOAD IMAGE ===============

image = cv2.imread(INPUT_IMAGE)

if image is None:
    raise FileNotFoundError(
        f"Image not found: {INPUT_IMAGE}"
    )

image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

print("Image loaded successfully!")