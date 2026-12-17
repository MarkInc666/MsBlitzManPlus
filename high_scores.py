"""Persistent arcade leaderboard and initials editor."""
ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.'
LIMIT = 10
MENU_MS = 15000
SCORES_MS = 10000

def load_scores(config):
    scores=[]
    raw=config.get('scores', [])
    for entry in raw if isinstance(raw,list) else []:
        if not isinstance(entry,dict): continue
        name=entry.get('name'); score=entry.get('score')
        if isinstance(name,str) and len(name)==3 and all(c in ALPHABET for c in name) and type(score) is int and score>0:
            scores.append(dict(name=name,score=score))
    if 'scores' not in config and type(config.get('high')) is int and config['high']>0:
        scores.append(dict(name='...',score=config['high']))
    return sorted(scores,key=lambda e:-e['score'])[:LIMIT]

def qualifies(scores,score):
    return score>0 and (len(scores)<LIMIT or score>scores[-1]['score'])

def insert_score(scores,name,score):
    if not qualifies(scores,score): return scores
    if len(name)!=3 or any(c not in ALPHABET for c in name): raise ValueError('Invalid initials')
    return sorted([*scores,dict(name=name,score=score)],key=lambda e:-e['score'])[:LIMIT]

class Initials:
    def __init__(self): self.chars=list('AAA'); self.pos=0
    def cycle(self,step): self.chars[self.pos]=ALPHABET[(ALPHABET.index(self.chars[self.pos])+step)%len(ALPHABET)]
    def advance(self):
        if self.pos==2: return ''.join(self.chars)
        self.pos+=1
    def back(self): self.pos=max(0,self.pos-1)
