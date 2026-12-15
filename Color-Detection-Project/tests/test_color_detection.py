"""Focused tests for image decoding and color calculations."""

import unittest

import cv2
import numpy as np

from color_detection import (
    decode_image,
    get_dominant_colors,
    nearest_color_name,
    rgb_to_bgr,
    rgb_to_hex,
    rgb_to_hsv,
)


class ColorDetectionTests(unittest.TestCase):
    def test_rgb_conversions(self) -> None:
        self.assertEqual(rgb_to_bgr((255, 0, 0)), (0, 0, 255))
        self.assertEqual(rgb_to_hex((255, 16, 0)), "#FF1000")
        self.assertEqual(rgb_to_hsv((255, 0, 0)), (0, 255, 255))
        self.assertEqual(nearest_color_name((255, 0, 0)), "red")

    def test_invalid_rgb_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            rgb_to_hex((256, 0, 0))

    def test_decode_image_converts_bgr_to_rgb(self) -> None:
        source_bgr = np.zeros((2, 2, 3), dtype=np.uint8)
        source_bgr[:] = (0, 0, 255)
        success, encoded = cv2.imencode(".png", source_bgr)
        self.assertTrue(success)

        decoded = decode_image(encoded.tobytes())
        self.assertTrue(np.all(decoded == (255, 0, 0)))

    def test_invalid_image_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            decode_image(b"not an image")

    def test_dominant_colors_are_ranked_by_cluster_size(self) -> None:
        image = np.zeros((10, 10, 3), dtype=np.uint8)
        image[:7] = (255, 0, 0)
        image[7:] = (0, 0, 255)

        colors = get_dominant_colors(image, count=5)
        self.assertEqual(len(colors), 2)
        self.assertGreater(colors[0].percentage, colors[1].percentage)
        self.assertEqual(colors[0].rgb, (255, 0, 0))


if __name__ == "__main__":
    unittest.main()
