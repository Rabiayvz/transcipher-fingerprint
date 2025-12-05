from typing import Tuple

import cv2
import numpy as np


def extract_features(
    image_path: str,
    size: Tuple[int, int] = (128, 128),
    cell_size: int = 8,
    block_size: int = 2,
    nbins: int = 9,
) -> np.ndarray:
    """
    Daha ayırt edici HOG tabanlı feature extractor:

    - resmi okur
    - griye çevirir
    - size'a resize eder (varsayılan 128x128)
    - Histogram of Oriented Gradients (HOG) çıkarır
    - flatten edip vektör döner

    Bu, düz 32x32 flatten'e göre:
    - kenar yönlerini dikkate alır
    - ridge pattern'leri daha iyi temsil eder
    """

    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Görüntü okunamadı: {image_path}")

    # Normalize boyut
    img = cv2.resize(img, size)

    # Biraz noise azaltma / kontrast iyileştirme (opsiyonel ama faydalı)
    img = cv2.GaussianBlur(img, (3, 3), 0)

    # HOG parametreleri
    win_size = size
    block_size_px = (block_size * cell_size, block_size * cell_size)
    block_stride_px = (cell_size, cell_size)
    cell_size_px = (cell_size, cell_size)

    hog = cv2.HOGDescriptor(
        _winSize=win_size,
        _blockSize=block_size_px,
        _blockStride=block_stride_px,
        _cellSize=cell_size_px,
        _nbins=nbins,
    )

    feat = hog.compute(img)  # shape: (N, 1)
    feat = feat.flatten().astype("float32")

    # L2 normalize (cosine similarity için güzel olur)
    norm = np.linalg.norm(feat) + 1e-8
    feat = feat / norm

    return feat
