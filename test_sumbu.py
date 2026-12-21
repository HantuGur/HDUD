"""Jalankan dengan python -m unittest -v test_sumbu dari folder ini."""

import unittest
import numpy as np
from PIL import Image
from algebra import solve
from charts import build
from geometry import matrix, compare, read_photo, png


class Vectors(unittest.TestCase):
    def test_examples(self):
        for i, expected in enumerate(
            ([4, 4], [2, 4], [-6, -8], 3, None, 5, 53.13010235415598, [3, 0])
        ):
            if i == 4:
                continue
            with self.subTest(i=i):
                np.testing.assert_allclose(solve(i, [3, 4], [1, 0], -2).value, expected)

    def test_cross(self):
        a = [4, 1, 2]
        b = [1, 3, 1]
        r = solve(4, a, b).value
        np.testing.assert_array_equal(r, [-5, -2, 11])
        self.assertEqual(a @ r, 0)
        self.assertEqual(b @ r, 0)
        with self.assertRaises(ValueError):
            solve(4, [1, 0], [0, 1])

    def test_orthogonal_projection(self):
        a = np.array([1, -2, 3])
        b = np.array([4, -4, 1])
        self.assertAlmostEqual((a - solve(7, a, b).value) @ b, 0)

    def test_zero(self):
        for i in [6, 7]:
            self.assertIsNone(solve(i, [1, 0], [0, 0]).value)
        self.assertEqual(solve(5, [0, 0], [0, 0]).value, 0)
        self.assertEqual(solve(6, [1, 0], [-1, 0]).value, 180)

    def test_charts(self):
        for n in [2, 3]:
            for i in range(8):
                if i == 4 and n == 2:
                    continue
                for a, b in [
                    (np.zeros(n), np.zeros(n)),
                    (np.array([-3.0, 1.0, 4.0][:n]), np.array([1.0, 3.0, 0.0][:n])),
                ]:
                    fig, _ = build(i, a, b, solve(i, a, b))
                    self.assertTrue(fig.data)
                    self.assertEqual(
                        fig.data[-1].type, "scatter" if n == 2 else "scatter3d"
                    )


class Images(unittest.TestCase):
    def setUp(self):
        self.im = Image.new("RGBA", (7, 7))
        self.im.putpixel((4, 3), (215, 30, 80, 255))

    def test_pixel_positions(self):
        for args, pos in [
            ((0, 90), (3, 2)),
            ((0, -90), (3, 4)),
            ((2, 0), (4, 3)),
            ((2, 1), (2, 3)),
            ((2, 2), (3, 2)),
            ((2, 3), (3, 4)),
            ((2, 4), (2, 3)),
            ((4, 2, 1), (6, 3)),
        ]:
            with self.subTest(args=args):
                orig, result = compare(self.im, matrix(*args))
                self.assertEqual(orig.size, result.size)
                self.assertEqual(result.getpixel(pos)[3], 255)

    def test_all_matrices(self):
        for args, result in [
            ((0, 90), [-2, 3, 1]),
            ((1, 2, 0.5), [6, 1, 1]),
            ((2, 1), [-3, 2, 1]),
            ((3, 0.5, 0), [4, 2, 1]),
            ((3, 0, 2), [3, 8, 1]),
            ((4, 5, 1), [8, 3, 1]),
        ]:
            np.testing.assert_allclose(matrix(*args) @ [3, 2, 1], result)

    def test_identity(self):
        for args in [(0, 0), (1, 1, 1), (3, 0, 0), (4, 0, 0)]:
            a, b = compare(self.im, matrix(*args))
            self.assertEqual(a.tobytes(), b.tobytes())
            self.assertEqual(a.tobytes(), self.im.tobytes())

    def test_png(self):
        self.assertEqual(read_photo(png(self.im))[0].tobytes(), self.im.tobytes())

    def test_bad_file(self):
        with self.assertRaises(OSError):
            read_photo(b"not a picture")


if __name__ == "__main__":
    unittest.main()
