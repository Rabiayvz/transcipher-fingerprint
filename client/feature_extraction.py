# client/feature_extraction.py
from typing import Tuple

import cv2
import numpy as np


def extract_features(
    image_path: str,
    size: Tuple[int, int] = (32, 32),
) -> np.ndarray:
    """
    Basit demo feature extractor:
    - resmi okur
    - griye çevirir
    - size'a resize eder
    - [0,1] aralığına normalizasyon
    - flatten (vektör)
    """
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Görüntü okunamadı: {image_path}")

    img = cv2.resize(img, size)
    img = img.astype("float32") / 255.0
    feat = img.flatten()
    return feat
