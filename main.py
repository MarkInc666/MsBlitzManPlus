import pygame as pg
import json, random, math
from pathlib import Path
from game import Game,ROOT
from credits import scene, STEP_MS, NAMES, END
from pixel_text import PixelFont
from high_scores import load_scores, qualifies, insert_score, Initials, MENU_MS, SCORES_MS

GAME_OVER_MS = 5000

def frames(image):
    return [image.subsurface((x,y,16,16)).copy() for y in range(0,image.get_height(),16) for x in range(0,image.get_width(),16)]
def main():
    pg.init(); screen=pg.display.set_mode((960,720),pg.RESIZABLE);pg.display.set_caption('Ms BlitzMan — Python preview');canvas=pg.Surface((320,240)); clock=pg.time.Clock();font=PixelFont()
    def image(n):
        s=pg.image.load(str(ROOT/'assets/IMAGES'/f'{n}.bmp')).convert();s.set_colorkey((0,0,0));return s
    sprites={n:frames(image(n)) for n in ('pac','ghosts','prizes','numbers','points')}; raw=image('blocks');pal=image('palette');misc=image('misc');sounds={}
    if pg.mixer.get_init():
        for p in (ROOT/'assets/SOUNDS').glob('*.wav'):
            try:sounds[p.stem]=pg.mixer.Sound(str(p))
            except pg.error:pass
    def play(n):
        if n in sounds:sounds[n].play()
    settings_path=ROOT/'settings.json'
    try: config=json.loads(settings_path.read_text())
    except (OSError,ValueError): config={}
    skill=max(0,min(4,int(config.get('skill',1)))); high=max(0,int(config.get('high',0))); unlocked=max(24,min(99,int(config.get('unlocked',24)))); start=max(0,min(unlocked,int(config.get('start',0)))); control=int(config.get('control',0))%2
    scores=load_scores(config); high=scores[0]["score"] if scores else 0
    def save():
        try: settings_path.write_text(json.dumps(dict(skill=skill,high=high,unlocked=unlocked,start=start,control=control,scores=scores)))
        except OSError: pass
    pg.joystick.init(); joy=None; help_screen=False; credits=True; startup_credits=True; credit_tick=0; linepause=False; pausepos=[[random.uniform(0,220),random.uniform(10,200),random.uniform(-3,3),random.uniform(-3,3)] for _ in range(10)]
    loops={}; active=set()
    if pg.mixer.get_init():
        pg.mixer.set_num_channels(16);pg.mixer.set_reserved(3)
        loops={n:pg.mixer.Channel(i) for i,n in enumerate(('lp-hum','lp-blue','lp-eyes'))}
    def loop_audio():
        desired=set()
        if not menu and not paused and game.state=='playing':
            desired.add('lp-blue' if any(g.state=='blue' for g in game.ghosts) else 'lp-hum')
            if any(g.state=='eyes' for g in game.ghosts):desired.add('lp-eyes')
        for n,ch in loops.items():
            if n in desired and n not in active and n in sounds:ch.play(sounds[n],loops=-1);active.add(n)
            elif n not in desired and n in active:ch.stop();active.discard(n)
    game=Game();last=-1;paused=False;menu=True;fullscreen=False;wanted=None;acc=0;running=True
    score_screen=False; menu_tick=0; initials=None; score_checked=False; over_started=None
    def text(s,y,color=(255,255,255)):
        im=font.render(s,True,color);canvas.blit(im,((320-im.get_width())//2,y))
    def actor(a,im):canvas.blit(im,(45+a.x//32,a.y//32))
    while running:
        dt=min(clock.tick(120),100);acc+=dt
        for e in pg.event.get():
            if e.type==pg.QUIT:running=False
            if e.type==pg.KEYDOWN:
                if e.key==pg.K_F11:
                    fullscreen=not fullscreen;screen=pg.display.set_mode((0,0),pg.FULLSCREEN) if fullscreen else pg.display.set_mode((960,720),pg.RESIZABLE)
                    continue
                if initials is not None:
                    if e.key==pg.K_UP:initials.cycle(1)
                    elif e.key==pg.K_DOWN:initials.cycle(-1)
                    elif e.key==pg.K_LEFT:initials.back()
                    elif e.key==pg.K_RETURN or (e.key==pg.K_RIGHT and initials.pos<2):
                        name=initials.advance()
                        if name is not None:
                            scores=insert_score(scores,name,game.score);high=scores[0]['score'];save()
                            initials=None;menu=True;score_screen=True;credits=False;menu_tick=0;paused=False
                    continue
                if not menu and game.state=='over':
                    continue  # Keep Game Over visible for the full five seconds.
                if menu:
                    menu_tick=0
                    if (credits or score_screen) and e.key in (pg.K_RETURN,pg.K_F4,pg.K_ESCAPE,pg.K_F5):
                        credits=False;score_screen=False;startup_credits=False;continue
                if e.key==pg.K_ESCAPE:
                    if menu and (help_screen or credits):help_screen=False;credits=False
                    elif menu:running=False
                    else:menu=True;paused=False
                if menu and not help_screen and not credits and not score_screen:
                    if e.key==pg.K_F1:start=(start+1)%(unlocked+1);save()
                    if e.key==pg.K_F2:control=1-control;save()
                    if e.key==pg.K_F3:skill=(skill+1)%5;save()
                    if e.key==pg.K_F5:help_screen=True
                    if e.key==pg.K_F6:credits=True;startup_credits=False;credit_tick=0
                    if e.key==pg.K_F7:score_screen=True;menu_tick=0
                elif menu and e.key==pg.K_F5:help_screen=False;credits=False
                if e.key==pg.K_l:linepause=not linepause
                if e.key in (pg.K_RETURN,pg.K_F4):
                    if menu and not help_screen and not credits and not score_screen:
                        game=Game(start,skill);score_checked=False;over_started=None;menu=False;wanted=None;paused=False;acc=0;play('start')
                if e.key==pg.K_p and not menu and game.state!='over':paused=not paused
                if e.key==pg.K_F5 and not menu and game.state!='over':game.next_level();wanted=None
                if e.key in (pg.K_UP,pg.K_RIGHT,pg.K_DOWN,pg.K_LEFT):wanted=(pg.K_UP,pg.K_RIGHT,pg.K_DOWN,pg.K_LEFT).index(e.key)
        if control and pg.joystick.get_count():
            if joy is None:
                joy=pg.joystick.Joystick(0);joy.init()
            x,y=joy.get_hat(0) if joy.get_numhats() else (0,0);y=-y
            if not x and not y and joy.get_numaxes()>=2:x,y=joy.get_axis(0),joy.get_axis(1)
            if max(abs(x),abs(y))>.35:wanted=(1 if x>0 else 3) if abs(x)>abs(y) else (2 if y>0 else 0)
        else:joy=None
        if not control or joy is None:
            keys=pg.key.get_pressed()
            wanted=next((d for d,k in ((2,pg.K_DOWN),(0,pg.K_UP),(1,pg.K_RIGHT),(3,pg.K_LEFT)) if keys[k]),None)
        elif max(abs(x),abs(y))<=.35:wanted=None
        zoom=pg.key.get_pressed()[pg.K_SPACE] or bool(joy and joy.get_numbuttons() and joy.get_button(0))
        while acc>=12:
            acc-=12
            if not paused and not menu:game.step(wanted,zoom)
        if not menu and game.state=='over' and not score_checked:
            if over_started is None:over_started=pg.time.get_ticks()
            elif pg.time.get_ticks()-over_started>=GAME_OVER_MS:
                score_checked=True
                if game.level>unlocked:unlocked=game.level;start=unlocked;save()
                if qualifies(scores,game.score):initials=Initials()
                else:menu=True;paused=False;wanted=None;acc=0;menu_tick=0
        loop_audio()
        for n in game.events:play(n)
        game.events.clear()
        if last!=game.level:
            last=game.level;colored=raw.copy()
            for y in range(raw.get_height()):
                for x in range(raw.get_width()):
                    r,g,b,_=raw.get_at((x,y));i=4*(r>128)+2*(g>128)+(b>128)
                    if i:colored.set_at((x,y),pal.get_at((4 if i==7 else i,last)))
            blocks=frames(colored)
        if menu and not help_screen:
            if credits:
                credit_tick+=dt
                if credit_tick>=END*STEP_MS:
                    credits=False;score_screen=not startup_credits;startup_credits=False;menu_tick=0
            else:
                menu_tick+=dt
                if score_screen and menu_tick>=SCORES_MS:
                    score_screen=False;menu_tick=0
                elif not score_screen and menu_tick>=MENU_MS:
                    credits=True;credit_tick=0;menu_tick=0
        canvas.fill((0,0,0))
        if initials is not None:
            canvas.blit(misc.subsurface((0,64,96,48)),(112,16))
            text('NEW HIGH SCORE!',82,(255,255,0))
            text(f'{game.score:06d}',99)
            text('ENTER YOUR INITIALS',121)
            for i,c in enumerate(initials.chars):
                im=font.render(c,False,(255,255,0) if i==initials.pos else (255,255,255))
                canvas.blit(pg.transform.scale(im,(15,27)),(130+i*23,140))
                if i==initials.pos:pg.draw.rect(canvas,(255,255,0),(130+i*23,168,15,2))
            text('UP / DOWN: SELECT',190)
            text('LEFT: BACK  RIGHT / ENTER: NEXT',205)
            text('ENTER ON LAST LETTER TO SAVE',220)
        elif menu:
            if not score_screen:canvas.blit(misc.subsurface((0,64,96,48)),(106,28))
            if help_screen:
                for i,t in enumerate(('Keyboard: arrows / SPACE to zoom','Joystick: direction / fire to zoom','Eat prizes for zoom power','P: pause    L: line pause','F5: skip board during game','F11: fullscreen   ESC: menu','F5 or ESC to return')):text(t,90+i*19)
            elif score_screen:
                text('HIGH SCORES',14,(255,255,0))
                for i in range(10):
                    entry=scores[i] if i<len(scores) else None
                    name=entry['name'] if entry else '...'
                    value=f"{entry['score']:06d}" if entry else '------'
                    text(f'{i+1:2d}.   {name}   {value:>10}',40+i*16,(255,255,0) if i==0 else (255,255,255))
                text('ENTER / ESC TO MENU',220)
            elif credits:
                ghosts,pac,named=scene(credit_tick//STEP_MS)
                for i,x,y,f in ghosts:
                    canvas.blit(sprites['ghosts'][f],(x,y))
                    color=sprites['ghosts'][i*8].get_at((7,1))
                    canvas.blit(font.render(NAMES[i],True,color),(130,90+i*16))
                if pac:
                    x,y,f=pac
                    canvas.blit(sprites['pac'][f],(x,y))
                if named:canvas.blit(font.render('Ms BlitzMan +',True,(255,255,0)),(130,200))
                text('ENTER / ESC to menu',228)
            else:
                text('Original game by Mark Incitti',80)
                text('Amiga - Blitz Basic II (1994)',93)
                text('PC - Blitz Basic (2001) / Python (2026)',106)
                text(f'F1: Starting level - {start+1}',125)
                canvas.blit(sprites['prizes'][start],(250,122))
                text('F2: Controls - '+('Joystick' if control else 'Keyboard'),140)
                text('F3: Skill - '+('Easy','Normal','Medium','Hard','Hard++')[skill],155)
                text('F4 / ENTER: Start game',170)
                text('F5: Help   F6: Credits',185)
                text(f'High score: {high:06d}   F7: Scores',201)
                text('Python preview 0.13',225)
        else:
            for y,row in enumerate(game.board):
                for x,v in enumerate(row):
                    if v==51:
                        if game.timer%8==0:canvas.blit(blocks[2],(45+x*10,y*10))
                    elif v<65:canvas.blit(blocks[54 if v==53 and game.timer%32<16 else v],(45+x*10,y*10))
            if game.prize:
                p=game.prize
                canvas.blit(sprites['prizes'][game.level],(45+p.x//32,max(0,p.y//32+int(p.bounce_height/2)+2)))
            else:canvas.blit(sprites['prizes'][game.level],(155,90))
            for g in game.ghosts:
                f=52 if g.state=='eyes' else (50 if g.blue<160 and game.timer%8<4 else 48) if g.state=='blue' else g.ident*8+(4,0,6,2)[g.direction];actor(g,sprites['ghosts'][f+game.timer//16%2])
            f=(6,0,9,3)[game.pac.direction]+(1,0,1,2)[game.timer//4%4]
            if game.state=='dead':f=12+min(3,(125-game.delay)//25)
            if 4<game.pac.x//32<216:actor(game.pac,sprites['pac'][f])
            canvas.blit(misc.subsurface((0,48,22,6)),(52,0));pg.draw.rect(canvas,(255,255,0),(75,1,game.zoom,4));pg.draw.rect(canvas,(255,0,0),(74,0,200,6),1)
            for i,c in enumerate(f'{game.score%1000000:06d}'):canvas.blit(sprites['numbers'][30+int(c)],(105+i*12,210))
            for i in range(min(5,game.lives-1)):canvas.blit(sprites['pac'][0],(45+i*12,210))
            for i in range(min(4,game.level+1)):canvas.blit(sprites['prizes'][game.level-i],(260-i*17,210))
            text(f'Board {game.level+1}',230)
            for x,y,f,t in game.points:canvas.blit(sprites['points'][min(105,max(0,f))],(45+x//32,y//32))
            if game.nozoom:canvas.blit(misc.subsurface((0,32,32,16)),(147,110))
            elif game.zoompower:canvas.blit(misc.subsurface((64,16,32,16)),(147,110))
            if paused:
                if linepause:canvas.fill((0,0,0))
                for i,p in enumerate(pausepos):
                    p[0]+=p[2]*dt/30;p[1]+=p[3]*dt/30
                    for j,lo,hi in ((0,0,230),(1,10,200)):
                        if not lo<=p[j]<=hi:p[j]=max(lo,min(hi,p[j]));p[j+2]*=-1
                    if linepause and i:pg.draw.line(canvas,(255,255,255),(45+p[0],p[1]),(45+pausepos[i-1][0],pausepos[i-1][1]))
                    elif not linepause and i<6:canvas.blit(misc.subsurface((2+i*5,16,4,16)),(45+p[0],p[1]))
                    elif not linepause and game.level+i-9>=0:canvas.blit(sprites['prizes'][game.level+i-9],(45+p[0],p[1]))
            elif game.state=='ready':canvas.blit(misc.subsurface((32,0,32,16)),(147,110))
            elif game.state=='over':canvas.blit(misc.subsurface((0,0,32,16)),(147,110))
            elif game.state=='clear':
                if game.delay//12%2:canvas.fill((0,0,0))
                else:canvas.blit(misc.subsurface((32,16,32,16) if game.zoom else (64,0,32,16)),(147,110))
        w,h=screen.get_size();s=min(w/320,h/240);s=int(s) if s>=1 else s;size=(max(1,int(320*s)),max(1,int(240*s)));screen.fill((0,0,0));screen.blit(pg.transform.scale(canvas,size),((w-size[0])//2,(h-size[1])//2));pg.display.flip()
    save();pg.quit()
if __name__=='__main__':main()
