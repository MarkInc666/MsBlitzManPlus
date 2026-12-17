"""Editor for the original 100 boards. Exports compatible files without overwriting originals."""
import pygame as pg
from game import ROOT,W,H
from copy import deepcopy
MAP=ROOT/'assets/MAPS/allmaps.bin'; PAL=ROOT/'assets/IMAGES/palette.bmp'
MASK=[0,255,0,170,130,10,40,160,2,32,8,128,138,168,162,42,34,136,187,238,62,143,227,248,131,14,56,224,254,251,239,191,250,235,175,190,234,171,174,186,142,232,163,58,139,184,226,46,136,136,136,255]
LOOK={m:i for i,m in enumerate(MASK) if 0<i<48}
NEIGH=[(-1,-1,1),(0,-1,2),(1,-1,4),(1,0,8),(1,1,16),(0,1,32),(-1,1,64),(-1,0,128)]
def retile(board,x,y):
    for yy in range(max(0,y-1),min(H,y+2)):
        for xx in range(max(0,x-1),min(W,x+2)):
            if not 0<board[yy][xx]<48:continue
            m=sum(bit for dx,dy,bit in NEIGH if 0<=xx+dx<W and 0<=yy+dy<H and 0<board[yy+dy][xx+dx]<52)
            for diag,a,b in ((1,2,128),(4,2,8),(16,8,32),(64,32,128)):
                if not(m&a and m&b):m &= ~diag
            board[yy][xx]=LOOK.get(m,2)
def main():
    pg.init();screen=pg.display.set_mode((900,610));pg.display.set_caption('Ms BlitzMan map editor');font=pg.font.Font(None,22);clock=pg.time.Clock()
    rows=MAP.read_bytes().splitlines(); maps=[[list(v-32 for v in r[:W]) for r in rows[i*22:i*22+H]] for i in range(100)]
    palette=pg.image.load(str(PAL)).convert();raw=pg.image.load(str(ROOT/'assets/IMAGES/blocks.bmp')).convert();level=0;mode=1;tile=3;reg=1;buffers={};undo=None;dirty=True;running=True;status='Exports leave original assets untouched.';pressed=False
    def snapshot():return (level,deepcopy(maps[level]),[palette.get_at((i,level)) for i in range(8)])
    def restore(s):
        nonlocal level,dirty
        level,b,c=s;maps[level]=deepcopy(b)
        for i,v in enumerate(c):palette.set_at((i,level),v)
        dirty=True
    def save():
        nonlocal status
        out=[]
        for i,b in enumerate(maps):
            for y,row in enumerate(b):out.append(bytes(v+32 for v in row)+rows[i*22+y][W:])
            out.append(rows[i*22+H])
        (MAP.parent/'tempmaps.bin').write_bytes(b'\r\n'.join(out)+b'\r\n');pg.image.save(palette,str(PAL.parent/'temppal.bmp'));status='Saved tempmaps.bin and temppal.bmp. Back up originals before replacing.'
    def label(t,x,y):screen.blit(font.render(t,True,(235,235,235)),(x,y))
    while running:
        for e in pg.event.get():
            if e.type==pg.QUIT:running=False
            if e.type==pg.KEYDOWN:
                k=e.key;b=maps[level]
                if k==pg.K_ESCAPE:running=False
                if pg.K_F1<=k<=pg.K_F4:mode=k-pg.K_F1+1
                if k in (pg.K_F5,pg.K_F6,pg.K_F7):
                    undo=snapshot()
                    if k==pg.K_F5:
                        cage=[[0,0,0,0,0],[0,6,16,5,0],[0,48,0,17,0],[0,50,0,17,0],[0,49,0,17,0],[0,7,16,4,0],[0,0,0,0,0]]
                        for x,col in enumerate(cage):
                            for y,v in enumerate(col):b[7+y][8+x]=v
                        b[15][11]=0
                    elif k==pg.K_F6:
                        for y in range(H):
                            for x in range(W):
                                if x in (0,W-1) or y in (0,H-1):b[y][x]=3
                        for y in range(H):
                            for x in range(W):retile(b,x,y)
                    else:
                        for y in range(1,H-1):
                            for x in range(1,W-1):
                                if b[y][x]==0:b[y][x]=52
                        for x in (10,11,12):b[9][x]=0
                        b[15][11]=0
                if k==pg.K_F8 and undo is not None:old=snapshot();restore(undo);undo=old
                if k in (pg.K_F9,pg.K_F10,pg.K_F11,pg.K_F12):level=(level+{pg.K_F9:-10,pg.K_F10:-1,pg.K_F11:1,pg.K_F12:10}[k])%100;dirty=True
                if k in (pg.K_LEFT,pg.K_RIGHT):reg=(reg+(1 if k==pg.K_RIGHT else -1))%8
                keys={pg.K_KP7:(0,-5),pg.K_KP9:(0,5),pg.K_KP4:(1,-5),pg.K_KP6:(1,5),pg.K_KP1:(2,-5),pg.K_KP3:(2,5)}
                if k in keys:
                    undo=snapshot();i,d=keys[k];c=list(palette.get_at((reg,level)));c[i]=(c[i]+d)%256;palette.set_at((reg,level),c);dirty=True
                if pg.K_0<=k<=pg.K_9:
                    if e.mod & pg.KMOD_SHIFT and k in buffers:undo=snapshot();_,b,c=buffers[k];restore((level,b,c))
                    elif not e.mod & pg.KMOD_SHIFT:buffers[k]=snapshot()
                if k==pg.K_s and e.mod & pg.KMOD_CTRL:save()
        if dirty:
            colored=raw.copy()
            for y in range(raw.get_height()):
                for x in range(raw.get_width()):
                    r,g,b,_=raw.get_at((x,y));i=4*(r>128)+2*(g>128)+(b>128)
                    if i:colored.set_at((x,y),palette.get_at((4 if i==7 else i,level)))
            tiles=[pg.transform.scale(colored.subsurface((x,y,16,16)),(32,32)) for y in range(0,colored.get_height(),16) for x in range(0,colored.get_width(),16)];dirty=False
        mx,my=pg.mouse.get_pos();left,_,right=pg.mouse.get_pressed();x=(mx-20)//20;y=(my-40)//20
        if left or right:
            if not pressed:undo=snapshot()
            if 0<=x<W and 0<=y<H:
                b=maps[level];v=0 if right else (3,52,53,tile)[mode-1]
                if b[y][x]!=v:b[y][x]=v;retile(b,x,y) if right or mode==1 else None
            elif left and 520<=mx<840 and 40<=my<264:
                candidate=(my-40)//32*10+(mx-520)//32
                if candidate<54:tile=candidate;mode=4
        pressed=left or right
        screen.fill((0,0,0));label(f'Board {level+1}/100  |  Mode {mode}  |  Tile {tile}  |  Palette register {reg}',20,10)
        for y,row in enumerate(maps[level]):
            for x,v in enumerate(row):
                if 0<v<len(tiles):screen.blit(tiles[v],(20+x*20,40+y*20))
        for i in range(54):screen.blit(tiles[i],(520+i%10*32,40+i//10*32))
        pg.draw.rect(screen,(255,255,0),(520+tile%10*32,40+tile//10*32,32,32),1)
        for i in range(8):pg.draw.rect(screen,palette.get_at((i,level)),(520+i*32,275,28,25))
        for i,t in enumerate(('F1 walls / F2 dots / F3 pills / F4 tile','F5 cage / F6 border / F7 fill dots','F8 undo / F9-F12 navigate boards','Left/right: palette register','Numpad 7/9 red, 4/6 green, 1/3 blue','0-9 copy / Shift+0-9 paste','Ctrl+S export / Esc quit')):label(t,510,310+i*23)
        label(status,20,505);label('Left mouse paints, right mouse erases. Save before quitting.',20,535);pg.display.flip();clock.tick(30)
    pg.quit()
if __name__=='__main__':main()
