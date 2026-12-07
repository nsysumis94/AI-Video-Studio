import json
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from src.diagram import draw_diagram, trace, track_value, validate_diagram, waveform
from src.fonts import font


class DiagramTests(unittest.TestCase):
    def test_shared_phase(self):
        x = np.linspace(0, 1, 101)
        terms = [{"amplitude": 1}, {"amplitude": -1}]
        np.testing.assert_allclose(waveform(x, terms, 0), 0)
        terms[1]["phase"] = -0.125
        self.assertGreater(max(waveform(x, terms, 0)), 0.75)

    def test_timing_and_distance(self):
        self.assertEqual(track_value([[2, 0, 0], [2, 1, 10]], [0, 2, 10], 6), 5)
        self.assertEqual(trace([(0, 0), (2, 0), (2, 6)], 0.5)[-1], (2, 2))

    def test_network(self):
        path = Path(__file__).resolve().parents[1] / "examples/diagram.json"
        board = json.loads(path.read_text())
        validate_diagram(board)
        image = Image.new("RGB", (1920, 1080))
        draw_diagram(image, board, [0, 2, 5], 2, font)
        self.assertEqual(image.getpixel((960, 430)), (255, 189, 115))
        board["tracks"].clear()
        with self.assertRaises(ValueError):
            validate_diagram(board)
