"""Core game logic, based on Mark Incitti's Ms BlitzMan 1.31."""
from pathlib import Path
from dataclasses import dataclass
import random
ROOT=Path(__file__).resolve().parent
D=((0,-1),(1,0),(0,1),(-1,0)); W,H=23,21; CELL=320
PRIZES=[100,200,500,700,1000,2000,5000,3000,2000,1000]+list(range(1100,10001,100))
def load_maps():
    rows=(ROOT/'assets/MAPS/allmaps.bin').read_bytes().splitlines()
    if len(rows)!=2200 or any(len(r)!=24 for r in rows): raise ValueError('Invalid map file')
    return [[[v-32 or 255 for v in r[:W]] for r in rows[i*22:i*22+H]] for i in range(100)]
def sign(v): return (v>0)-(v<0)
@dataclass
class Actor:
    x:int; y:int; direction:int; speed:int
    state:str='deadly'; blue:int=0; wait:int=0; ident:int=0; cage:int=0
    bounce_height:int=0; bounce_direction:int=1; moving:bool=True
    @property
    def tile(self): return (round(self.x/CELL)%W,round(self.y/CELL)%H)
    @property
    def aligned(self): return self.x%CELL==0 and self.y%CELL==0
class Game:
    def __init__(self,level=0,skill=1):
        self.looped=False; self.maps=load_maps(); self.skill=skill; self.score=0; self.lives=[5,3,3,2,1][skill]; self.free=[20000,30000,50000,80000,100000][skill]; self.bonus=1; self.events=[]; self.level=level-1; self.next_level()
    def next_level(self):
        self.looped=self.looped or self.level==99; self.level=(self.level+1)%100; self.board=[r[:] for r in self.maps[self.level]]; self.remaining=sum(v in (52,53) for r in self.board for v in r); self.zoom=198; self.prizes=0; self.reset_positions()
    def reset_positions(self):
        speedlevel=99 if self.looped else self.level; self.points=[]; self.nozoom=0; self.zoompower=0; self.pac=Actor(11*CELL,15*CELL,3,12+speedlevel//10); self.ghosts=[Actor(11*CELL,9*CELL,1,max(8,10-i//2+speedlevel//10),wait=min(500,max(2,80+i*100-self.level*2)),ident=i,cage=1) for i in range([4,4,5,6,6][self.skill])]; self.prize=None; self.prize_phase=0; self.timer=0; self.slow=0; self.killed=0; self.state='ready'; self.delay=125
    def sound(self,name): self.events.append(name)
    def add(self,n):
        self.score+=n
        while self.score>=self.free*self.bonus: self.lives+=1; self.bonus+=1; self.sound('clap')
    def neighbor(self,x,y,d):
        dx,dy=D[d]; return ((x+dx)%W,(y+dy)%H)
    def options(self,a):
        x,y=a.tile
        return [d for d in range(4) if self.board[self.neighbor(x,y,d)[1]][self.neighbor(x,y,d)[0]]>51]
    def advance(self,a,speed,choose,tunnel_speed=None):
        # Preserve the original edge-to-edge tunnel wrap, without an extra tile.
        x,y=a.tile
        dx,dy=D[a.direction]
        if (dx and (a.x==0 or a.x==(W-1)*CELL) and a.aligned and a.direction in (1,3) and ((a.x==0 and dx<0) or (a.x==(W-1)*CELL and dx>0))) or (dy and ((a.y==0 and dy<0) or (a.y==(H-1)*CELL and dy>0)) and a.aligned):
            if dx:a.x=(W-1)*CELL if dx<0 else 0
            else:a.y=(H-1)*CELL if dy<0 else 0
            return
        if a.aligned:
            opts=self.options(a); a.direction=choose(a,opts)
            if a.direction not in opts:return
        dx,dy=D[a.direction]; pos=a.x if dx else a.y; delta=dx or dy
        if tunnel_speed is not None and ((dx and (a.x<CELL or a.x>(W-2)*CELL)) or (dy and (a.y<CELL or a.y>(H-2)*CELL))):speed=tunnel_speed
        distance=(CELL-pos%CELL) if delta>0 else (pos%CELL or CELL)
        step=min(speed,distance)
        a.x=(a.x+dx*step)%(W*CELL); a.y=(a.y+dy*step)%(H*CELL)
    def chase(self,a,opts,target,randomness,prize=False):
        # Original changedirg / changedirprize: bitmask junction rules.
        if not opts:return a.direction
        d=a.direction; mask=sum(1<<v for v in opts)
        x,y=a.tile; tx,ty=target; xd,yd=sign(tx-x),sign(ty-y)
        def horizontal():return 1 if (xd or random.choice((-1,1)))>0 else 3
        def vertical():return 2 if (yd or random.choice((-1,1)))>0 else 0
        if len(opts)==1:return opts[0]
        if d in opts and random.random()>=randomness:return d
        if mask==5:return d if d in opts else vertical()
        if mask==10:return d if d in opts else (1 if xd>=0 else 3)
        if len(opts)==2:return next((v for v in opts if v!=(d+2)%4),opts[0])
        if mask==7:return vertical() if d==3 else 1 if xd==1 else d
        if mask==11:return horizontal() if d==2 else 0 if yd==-1 else d
        if mask==13:return vertical() if d==1 else 3 if xd==-1 else d
        if mask==14:return horizontal() if d==0 else 2 if yd==1 else d
        if mask==15:
            if prize and random.random()<.4:return d
            if d in (0,2):return random.choice((1,3)) if random.random()<.6 else horizontal()
            return random.choice((0,2)) if random.random()<.6 else vertical()
        return d
    def move_pac(self,wanted):
        a=self.pac
        if wanted is not None and (a.aligned and wanted in self.options(a) or a.moving and wanted==(a.direction+2)%4):a.direction=wanted;a.moving=True
        if a.aligned and a.direction not in self.options(a):a.moving=False
        if a.moving:self.advance(a,max(1,a.speed//(2 if self.slow else 1)),lambda a,o:a.direction,a.speed)
        dx,dy=D[a.direction] if a.moving else (0,0)
        x=((a.x+dx*a.speed*2)//32+4)//10;y=((a.y+dy*a.speed*2)//32+4)//10
        x%=W;y%=H;v=self.board[y][x]
        if v in (52,53):
            self.board[y][x]=255; self.remaining-=1; self.slow=3; self.add(50 if v==53 else 10); self.sound('pill' if v==53 else 'dot')
            if v==53:
                self.killed=0
                for g in self.ghosts:
                    if g.state!='eyes':
                        if g.state!='blue' and not g.cage:g.direction=(g.direction+2)%4
                        g.state='blue';g.blue=1000-self.level*10
    def move_ghost(self,g):
        if g.blue:
            g.blue-=1
            if not g.blue and g.state=='blue':g.state='deadly'
        if g.cage==1:
            if g.wait>0:g.wait-=1;return
            g.y=max(7*CELL,g.y-8);g.direction=0
            if g.y==7*CELL:g.cage=0
            return
        if g.cage==2:
            g.y=min(9*CELL,g.y+8)
            if g.y==9*CELL:g.cage=1;g.state='deadly';g.wait=20+g.ident*max(0,20-self.level//5)
            return
        if g.state=='eyes' and g.aligned and g.tile==(11,7):g.cage=2;return
        target=self.pac.tile; chance=.6
        if g.ident>3 and random.random()<.2:target=self.prize.tile if self.prize else (11,9)
        if g.state=='blue':target=(2*g.tile[0]-target[0],2*g.tile[1]-target[1]);chance=.3
        if g.state=='eyes':target=(11,7);chance=.8
        speedlevel=99 if self.looped else self.level
        speed=32 if g.state=='eyes' else 8+speedlevel//10 if g.state=='blue' else g.speed
        self.advance(g,speed,lambda a,o:self.chase(a,o,target,chance),4+speedlevel//10)
    def bounce_prize(self,p):
        # Original moveprize: half-pixel steps, reversing at 0 and -16.
        if p.bounce_height <= -16 or p.bounce_height >= 0:
            p.bounce_direction = -p.bounce_direction
        p.bounce_height += p.bounce_direction
        if p.bounce_height == 0:
            self.sound("bounce")
    def step(self,wanted=None,zoom=False):
        if self.state!='playing':
            if self.state=='over':return
            self.delay-=1
            if self.delay<=0:
                if self.state=='dead':
                    self.lives-=1
                    if not self.lives:self.state='over';self.sound('over');return
                    if self.skill<3:self.zoom=198
                    self.reset_positions()
                elif self.state=='clear':self.next_level()
                else:self.state='playing'
            return
        self.points=[(x,y,f,t-1) for x,y,f,t in self.points if t>1]; self.nozoom=max(0,self.nozoom-1); self.zoompower=max(0,self.zoompower-1); self.timer+=1;self.slow=max(0,self.slow-1)
        if self.timer%2048==2047:
            for g in self.ghosts:
                if g.state=='deadly' and not g.cage:g.direction=(g.direction+2)%4
        count=2
        if zoom and self.zoom:self.zoom-=1;count=4
        elif zoom:self.nozoom=20
        for _ in range(count):self.move_pac(wanted)
        for _ in range(2):
            for g in self.ghosts:self.move_ghost(g)
        for g in self.ghosts:
            if g.state=='eyes':self.move_ghost(g)
        if self.timer%512==511 and self.prizes<3:
            self.prize_phase=(self.prize_phase+1)%9
            if self.prize_phase==1 and self.prize is None:self.prize=Actor(11*CELL,7*CELL,random.choice((1,3)),15)
        if self.prize:
            p=self.prize; phase=self.prize_phase
            target={1:(W,H),2:(-1,H),3:(-1,-1),4:(W,-1)}.get(phase,(11,9))
            if phase==0:target=(random.choice((-1,W)),random.choice((-1,H)))
            self.advance(p,15,lambda a,o:self.chase(a,o,target,.4,True),15)
            self.bounce_prize(p)
            if abs(p.x-self.pac.x)<192 and abs(p.y-self.pac.y)<192:self.add(PRIZES[self.level]);self.points.append((p.x,p.y,PRIZES[self.level]//100-1,110));self.zoompower=60;self.prizes+=1;self.zoom=min(198,self.zoom+75);self.prize=None;self.prize_phase=8;self.sound('prize')
            elif phase>1 and p.aligned and p.tile==(11,7):self.prize=None;self.prize_phase=8
        for g in self.ghosts:
            if g.cage:continue
            dx=abs(g.x//32-self.pac.x//32)*32;dy=abs(g.y//32-self.pac.y//32)*32
            if g.state=='blue' and dx<224 and dy<224:g.state='eyes';g.blue=0;self.add(200*2**self.killed);self.killed+=1;self.points.append((g.x,g.y,99+self.killed,110));self.sound('ghost')
            elif g.state=='deadly' and dx<128 and dy<128:self.state='dead';self.delay=125;self.points.clear();self.sound('death');return
        if not self.remaining:self.add(self.zoom*100);self.state='clear';self.delay=150;self.sound('clap')
