"""Fixed-rate character introductions based on the original credits routine."""
NAMES = ('Blinky','Pinky','Inky','Sue','Winky','Clyde')
STEP_MS = 16
DURATIONS = tuple(116 + (200-(90+i*16))//2+1 for i in range(6))
INTRO_END = sum(DURATIONS)
END = INTRO_END + 599

def scene(tick):
    tick=max(0,tick)%END
    ghosts=[]
    remaining=tick
    for i,duration in enumerate(DURATIONS):
        if remaining<0: break
        t=min(remaining,duration)
        x=max(90,320-2*t)
        y=max(90+i*16,200-2*max(0,t-115))
        frame=i*8+(2 if x>90 else 4 if y>90+i*16 else 6)+(t//8%2 if t<duration else 0)
        ghosts.append((i,x,y,frame))
        remaining-=duration
    pac=None; named=False
    if tick>=INTRO_END:
        c=6+tick-INTRO_END
        facing=0 if 213<=c<298 else 2 if 318<=c<394 else 6
        ghosts=[(i,90,90+i*16,i*8+facing) for i in range(6)]
        if c>198:
            left=min(159,c-198); right=max(0,min(c,401)-357)
            x=320-2*left+2*right
            f=(5 if c<358 else 2)-(1,2,1,0)[(min(c,401)-198)//4%4]
            pac=(x,200,f);named=c>403
    return ghosts,pac,named
