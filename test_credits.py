import unittest
from credits import scene, INTRO_END, END
class CreditsTest(unittest.TestCase):
    def test_sequence(self):
        self.assertEqual(len(scene(0)[0]),1)
        self.assertEqual(len(scene(INTRO_END)[0]),6)
        self.assertIsNone(scene(INTRO_END)[1])
        self.assertIsNotNone(scene(INTRO_END+220)[1])
        self.assertTrue(scene(INTRO_END+410)[2])
        self.assertEqual(scene(END),scene(0))
    def test_frames(self):
        for t in range(END):
            g,p,n=scene(t)
            self.assertTrue(all(0<=f<48 for i,x,y,f in g))
            if p:self.assertTrue(0<=p[2]<6)
