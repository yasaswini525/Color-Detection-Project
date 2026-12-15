"""Image and color-processing helpers for the color detection project."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from matplotlib.colors import CSS4_COLORS, to_rgb

RGB = tuple[int, int, int]

_COLOR_NAMES = tuple(CSS4_COLORS.keys())
_COLOR_RGB = np.asarray(
    [
        tuple(round(channel * 255) for channel in to_rgb(CSS4_COLORS[name]))
        for name in _COLOR_NAMES
    ],
    dtype=np.int16,
)


@dataclass(frozen=True)
class DominantColor:
    """A clustered image color and its estimated share of the image."""

    rgb: RGB
    name: str
    hex_code: str
    percentage: float


def decode_image(image_bytes: bytes) -> np.ndarray:
    """Decode uploaded JPG/PNG bytes and return an RGB uint8 image."""
    if not image_bytes:
        raise ValueError("The uploaded file is empty.")

    encoded = np.frombuffer(image_bytes, dtype=np.uint8)
    try:
        image_bgr = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    except cv2.error as error:
        raise ValueError("The file data is not a supported image.") from error

    if image_bgr is None or image_bgr.size == 0:
        raise ValueError("The file data is not a valid JPG, JPEG, or PNG image.")
    return cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)


def _validate_rgb(rgb: tuple[int, int, int]) -> RGB:
    """Check and normalize an RGB triplet."""
    if len(rgb) != 3:
        raise ValueError("An RGB color must contain exactly three channels.")
    values = tuple(int(value) for value in rgb)
    if any(value < 0 or value > 255 for value in values):
        raise ValueError("Each RGB channel must be between 0 and 255.")
    return values


def rgb_to_bgr(rgb: tuple[int, int, int]) -> RGB:
    """Reorder RGB channels into OpenCV's BGR channel order."""
    red, green, blue = _validate_rgb(rgb)
    return blue, green, red


def rgb_to_hsv(rgb: tuple[int, int, int]) -> RGB:
    """Convert RGB to OpenCV HSV (H: 0–179, S/V: 0–255)."""
    validated = _validate_rgb(rgb)
    pixel = np.asarray([[validated]], dtype=np.uint8)
    hsv = cv2.cvtColor(pixel, cv2.COLOR_RGB2HSV)[0, 0]
    return tuple(int(channel) for channel in hsv)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    """Format an RGB triplet as a web-style hexadecimal color."""
    red, green, blue = _validate_rgb(rgb)
    return f"#{red:02X}{green:02X}{blue:02X}"


def nearest_color_name(rgb: tuple[int, int, int]) -> str:
    """Return the closest CSS4 color name using RGB Euclidean distance."""
    color = np.asarray(_validate_rgb(rgb), dtype=np.int32)
    distances = np.sum((_COLOR_RGB - color) ** 2, axis=1)
    return _COLOR_NAMES[int(np.argmin(distances))]


def get_dominant_colors(
    image_rgb: np.ndarray, count: int = 5
) -> list[DominantColor]:
    """Cluster image pixels and return the most common representative colors."""
    if not isinstance(image_rgb, np.ndarray):
        raise ValueError("The image must be a NumPy array.")
    if image_rgb.ndim != 3 or image_rgb.shape[2] != 3 or image_rgb.size == 0:
        raise ValueError("The image must have a non-empty RGB shape (height, width, 3).")
    if image_rgb.dtype != np.uint8:
        raise ValueError("Image channels must use the uint8 range 0–255.")
    if not isinstance(count, int) or count < 1:
        raise ValueError("The number of color clusters must be a positive integer.")

    height, width = image_rgb.shape[:2]
    scale = min(1.0, 160 / width, 160 / height)
    if scale < 1.0:
        sample = cv2.resize(
            image_rgb,
            (max(1, round(width * scale)), max(1, round(height * scale))),
            interpolation=cv2.INTER_AREA,
        )
    else:
        sample = image_rgb

    pixels = np.ascontiguousarray(sample.reshape(-1, 3), dtype=np.float32)
    cluster_count = min(count, len(pixels))
    if cluster_count == 1:
        centers = np.mean(pixels, axis=0, keepdims=True)
        labels = np.zeros(len(pixels), dtype=np.int32)
    else:
        criteria = (
            cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
            30,
            1.0,
        )
        try:
            _, labels, centers = cv2.kmeans(
                pixels,
                cluster_count,
                None,
                criteria,
                3,
                cv2.KMEANS_PP_CENTERS,
            )
        except cv2.error as error:
            raise ValueError("OpenCV could not cluster the image pixels.") from error
        labels = labels.reshape(-1)

    cluster_sizes = np.bincount(labels, minlength=cluster_count)
    ordered_indices = np.argsort(cluster_sizes)[::-1]

    # Rounded centers can coincide; combine those clusters before displaying them.
    combined: dict[RGB, int] = {}
    for cluster_index in ordered_indices:
        rgb = tuple(
            int(channel)
            for channel in np.clip(np.rint(centers[cluster_index]), 0, 255)
        )
        combined[rgb] = combined.get(rgb, 0) + int(cluster_sizes[cluster_index])

    total_pixels = int(cluster_sizes.sum())
    return [
        DominantColor(
            rgb=rgb,
            name=nearest_color_name(rgb),
            hex_code=rgb_to_hex(rgb),
            percentage=100 * size / total_pixels,
        )
        for rgb, size in sorted(combined.items(), key=lambda item: item[1], reverse=True)[
            :count
        ]
    ]
