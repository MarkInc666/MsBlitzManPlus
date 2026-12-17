import unittest, random
from game import Game, Actor, CELL, W, H

class GameplayTests(unittest.TestCase):
    def test_junctions(self):
        g=Game(); a=Actor(10*CELL,10*CELL,3,12)
        self.assertEqual(g.chase(a,[0,1,2],(10,15),1),2)
        a.direction=1
        self.assertEqual(g.chase(a,[0,2,3],(10,0),1),0)
        self.assertEqual(g.chase(a,[1,3],(0,0),1),1)
    def test_tunnel_wrap(self):
        g=Game();a=Actor(0,10*CELL,3,12)
        g.advance(a,12,lambda a,o:3)
        self.assertEqual(a.x,(W-1)*CELL)
        a.direction=1;g.advance(a,12,lambda a,o:1)
        self.assertEqual(a.x,0)
    def test_prize_cycle(self):
        g=Game();g.state='playing';g.move_pac=lambda w:None;g.move_ghost=lambda a:None
        g.timer=510;g.step();self.assertEqual(g.prize_phase,1);self.assertIsNotNone(g.prize)
        g.prize=None;g.prize_phase=8;g.timer=1022;g.step();self.assertIsNone(g.prize)
        g.timer=1534;g.step();self.assertIsNotNone(g.prize)
    def test_bounce(self):
        g=Game();a=Actor(0,0,1,15)
        heights=[]
        for _ in range(32):g.bounce_prize(a);heights.append(a.bounce_height)
        self.assertEqual(min(heights),-16);self.assertEqual(heights[-1],0);self.assertEqual(g.events.count('bounce'),1)
    def test_all_boards(self):
        random.seed(123)
        for level in range(100):
            g=Game(level,level%5);g.state='playing'
            for tick in range(1200):
                if tick%25==0:wanted=random.choice([None,0,1,2,3])
                g.step(wanted,tick%30<5)
                for a in [g.pac,*g.ghosts]+([g.prize] if g.prize else []):
                    self.assertTrue(0<=a.x<W*CELL and 0<=a.y<H*CELL)
                g.events.clear()
if __name__=='__main__':unittest.main()
