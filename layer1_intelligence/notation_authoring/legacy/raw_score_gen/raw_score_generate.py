# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT

import cv2
import numpy as np
from skimage.morphology import skeletonize
from skimage.measure import label, regionprops
from skimage.transform import resize
from sklearn.linear_model import LinearRegression

class CalligraphyGridExtractor:
    """
    Extracts strokes from a calligraphy image, maps to 9x9 grid,
    and classifies stroke types automatically.
    """

    def __init__(self, grid_size=9, debug=False):
        self.grid_size = grid_size
        self.debug = debug
        self.example_strokes_characters = {}

    # -----------------------
    # Utility: classify stroke
    # -----------------------
    def classify_stroke(self, coords):
        if len(coords) < 2:
            return "dian"
        X = np.array([[x] for x, y in coords])
        y = np.array([y for x, y in coords])
        model = LinearRegression().fit(X, y)
        slope = model.coef_[0]

        # heuristic thresholds
        if abs(slope) < 0.3:
            return "heng"
        elif abs(slope) > 3:
            return "shu"
        elif slope < -0.3:
            return "na"
        else:
            return "pie"

    # -----------------------
    # Utility: map stroke to grid
    # -----------------------
    def map_to_grid(self, stroke_img):
        resized = resize(stroke_img.astype(float), (self.grid_size, self.grid_size), order=0) > 0.5
        coords = [(i, j) for i in range(self.grid_size) for j in range(self.grid_size) if resized[i, j]]
        return coords

    # -----------------------
    # Process single character
    # -----------------------
    def process_character(self, char_img):
        char_bin = (char_img > 127).astype(np.uint8)
        char_bin = 1 - char_bin  # invert: strokes = 1
        skeleton = skeletonize(char_bin)

        # label connected components (strokes)
        labeled = label(skeleton)
        strokes_coords = []
        for region in regionprops(labeled):
            minr, minc, maxr, maxc = region.bbox
            stroke_img = skeleton[minr:maxr, minc:maxc]
            coords = self.map_to_grid(stroke_img)
            if coords:
                strokes_coords.append(coords)
        return strokes_coords

    # -----------------------
    # Process full image
    # -----------------------
    def process_image(self, image_path):
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        _, thresh = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY_INV)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=lambda c: cv2.boundingRect(c)[0])

        for idx, c in enumerate(contours):
            x, y, w, h = cv2.boundingRect(c)
            char_img = img[y:y+h, x:x+w]
            stroke_groups = self.process_character(char_img)

            # convert to structured strokes
            strokes_list = []
            for coords in stroke_groups:
                stroke_type = self.classify_stroke(coords)
                if coords:
                    strokes_list.append({
                        "type": stroke_type,
                        "start": list(coords[0]),
                        "end": list(coords[-1])
                    })

            char_key = f"char_{idx}"
            self.example_strokes_characters[char_key] = {
                "strokes": strokes_list,
                "Structure": {
                    "comment": "auto-generated",
                    "character_size": 1.0,
                    "connections": {},
                    "hint": {"motion": "auto", "pressure": "medium", "gesture": "press-lift", "emphasis": "central"}
                }
            }
        return self.example_strokes_characters
    
# -------------------------------
# Convenience function
# -------------------------------
def extract_strokes(image_path, grid_size=9, debug=False):
    """
    Extract strokes from a calligraphy image and map them to a 9x9 grid.
    Returns a dictionary compatible with Shu Dao framework.
    """
    extractor = CalligraphyGridExtractor(grid_size=grid_size, debug=debug)
    return extractor.process_image(image_path)
