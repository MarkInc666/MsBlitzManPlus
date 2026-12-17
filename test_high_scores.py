import unittest
from high_scores import *
class HighScoresTests(unittest.TestCase):
    def test_migration(self): self.assertEqual(load_scores({'high':123}),[{'name':'...','score':123}])
    def test_order_limit_and_ties(self):
        scores=[]
        for n in range(1,12): scores=insert_score(scores,'ABC',n)
        self.assertEqual([e['score'] for e in scores],list(range(11,1,-1)))
        self.assertFalse(qualifies(scores,2));self.assertTrue(qualifies(scores,3))
        self.assertEqual([e['name'] for e in insert_score(scores,'XYZ',3)[-2:]],['ABC','XYZ'])
    def test_entry(self):
        i=Initials();i.cycle(-1);self.assertEqual(i.chars[0],'.');i.advance();i.cycle(26);i.advance();i.cycle(1);self.assertEqual(i.advance(),'.0B')
    def test_validation(self):
        self.assertEqual(load_scores({'scores':[None,{'name':'abc','score':1}]}),[])
        self.assertFalse(qualifies([],0))
if __name__=='__main__':unittest.main()
