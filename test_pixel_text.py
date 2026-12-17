import unittest
from pixel_text import GLYPHS, rows
class PixelTextTest(unittest.TestCase):
    def test_glyphs(self):
        for c,code in GLYPHS.items():
            self.assertEqual(len(code),14,c)
            self.assertTrue(all(0<=r<=31 for r in rows(c)),c)
    def test_digits(self):
        for c in '0123456789':
            self.assertEqual(len(rows(c)),7)
            self.assertNotEqual(rows(c)[0],0)
            self.assertNotEqual(rows(c)[-1],0)

    def test_uppercase_rendering(self):
        for c in 'abcdefghijklmnopqrstuvwxyz':
            self.assertEqual(rows(c), rows(c.upper()), c)
