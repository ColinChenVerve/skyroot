"""Parallax alpine scenery, foreground mountain pass and ice creatures."""
from functools import lru_cache
from random import Random
from math import cos, sin, pi
import pygame as pg
import volcano
import castle
from keep import CASTLE
from cinder import VOLCANO
from pygame.draw import polygon, line, circle, rect, ellipse
from frost import SUMMIT, WIPE
from adventure import ARENA_WIDTH, ARENA_HEIGHT, GROUND

DARK='#1d2346'
FROST='#c5efff'
WHITE='#fffaff'


def fir(img,x,y,h,near=True):
    colors = ('#243365','#36558b','#82afd9','#f4faff') if near else ('#506298','#6d86b5','#aac5e4','#c7dafa')
    rect(img,colors[0],(x-h//28,y-h//2,max(2,h//14),h//2))
    for k in reversed(range(5)):
        a=y-h+k*h//7
        w=int(h*(.11+.027*k))
        v=a+h//3
        polygon(img,colors[0],[(x,a),(x-w,v),(x,v-3),(x+w,v)])
        polygon(img,colors[1],[(x,a),(x,v-4),(x+w-1,v-1)])
        for d in (-1,1):
            off=max(3,h//15)
            polygon(img,colors[2],[(x,a),(x+d*w,v-off),(x+d*(w//2),v-2*off),(x,v-off)])
            polygon(img,colors[3],[(x,a),(x+d*w,v-off),(x+d*(w//2),v-2*off),(x,v-2*off)])
            if h>60:
                for n in range(3):
                    px=x+d*int(w*(.4+.22*n))
                    py=v-off*2+n*off//2
                    ellipse(img,colors[3],(px-off//2,py-2,off+2,3+off//3))


def peak(img,x,y,h,w,rng,colors):
    dark,mid,lit,shadow,ice=colors
    left,right=x-w,x+w
    base=y+h
    spine=x-w//6
    polygon(img,dark,[(left,base),(x,y),(right,base)])
    polygon(img,mid,[(x,y),(right,base),(spine,base)])
    for d in (-1,1):
        for i in range(13):
            f=rng.uniform(.25,.97)
            px=x+int(f*d*w*.75)
            py=y+int(f*h)
            polygon(img,rng.choice([mid if d<0 else lit,dark if d<0 else mid]),
                    [(px,py),(px+int(w*.22*d),py+int(h*.25)),(px+int(w*.16*d),py+int(h*.34))])
        points=[(x,y)]
        for i in range(9):
            u=i/8
            f=rng.uniform(.19,.57)
            points.append((x+int(w*u*f*d),y+int(h*f)))
        polygon(img,shadow if d<0 else ice,points)
        for k in range(4):
            px=x+rng.randint(-6,6)
            f=rng.uniform(.14,.37)
            polygon(img,ice if d>0 else lit,[(x,y),(px+int(f*w*d),y+int(f*h)),(px+int(f*w*d*.65),y+int(f*h*.85))])


@lru_cache(maxsize=1)
def sky_layers():
    rng=Random(72)
    sky=pg.Surface((512,288))
    stops=[(0,'#2c3177'),(66,'#6d72bc'),(130,'#ffb4bc'),(210,'#ffdecc'),(288,'#a7c7ed')]
    for (a,c),(b,end) in zip(stops,stops[1:]):
        for y in range(a,b):
            line(sky,pg.Color(c).lerp(pg.Color(end),(y-a)/(b-a)),(0,y),(512,y))
    for _ in range(95):
        x,y=rng.randint(0,511),rng.randrange(98)
        sky.set_at((x,y),WHITE)
    for r in (38,31,23):
        circle(sky,{38:'#8887c8',31:'#b5b4df',23:'#fff6dc'}[r],(338,62),r)
    for _ in range(45):
        x,y=rng.randrange(512),rng.randint(69,142)
        rect(sky,'#ffcee0',(x,y,rng.randint(6,43),rng.choice((1,1,2))))
    layers=[]
    for i,colors in enumerate([('#827eb4','#979ace','#aeaede','#cfc9e3','#ffe8ea'),
                               ('#414d89','#556aa5','#7286be','#9eb1de','#fff1f7')]):
        layer=pg.Surface((1024,320),pg.SRCALPHA)
        for u in range(0,1024,128):
            y=rng.randint(29,102) + 35*i
            for offset in (-1024,0,1024):
                peak(layer,u+offset,y,233,200,Random(55+u+i),colors)
        for j in range(1024):
            y=int(192+i*42+14*sin(j*pi/128))
            line(layer,colors[1],(j,y),(j,320))
            if i and j%16==0:
                fir(layer,j,y+5,rng.randint(28,78),False)
        layers.append(layer)
    mist=pg.Surface((512,288),pg.SRCALPHA)
    for y in range(288):
        line(mist,(182,190,232,round(16+112*min(1,y/228)**1.5)),(0,y),(512,y))
    return sky,layers,mist


def sky(img,cx,cy,t):
    backdrop,layers,mist=sky_layers()
    img.blit(backdrop,(0,0))
    for i,layer in enumerate(layers):
        x=-round(cx*(.085+.145*i))%1024
        y=-round(cy*(.11+.17*i))
        for dx in (x,x-1024):
            img.blit(layer,(dx,y))
    img.blit(mist,(0,0))


def crystal(img,x,y,h,lean):
    v=y-h
    w=max(2,h//5)
    polygon(img,'#4351ac',[(x-w,y),(x+lean-w,v+w),(x+lean,v),(x+lean+w,v+w),(x+w,y)])
    polygon(img,'#55d3ff',[(x-w+1,y),(x+lean-w+1,v+w),(x+lean,v),(x,y)])
    polygon(img,'#a7ffff',[(x+lean-w,v+w),(x+lean,v),(x+lean+w,v+w),(x+lean,v+2*w)])
    line(img,WHITE,(x+lean,v),(x+lean-w,v+w))


@lru_cache(maxsize=18)
def snow_island(island):
    rng=Random(island.seed)
    w=island.right-island.left
    img=pg.Surface((w+144,312),pg.SRCALPHA)
    x,y=72,132
    if island.site in ('ridge','summit'):
        return mountain(island)
    if not island.site:
        side=rng.choice((-1,1))
        tx=x+w//2+side*(w//2-20)
        fir(img,tx,y,rng.randint(60,106))
        if w>95:
            fir(img,tx-24*side,y,rng.randint(26,63))
        for k in range(3):
            crystal(img,x+w//2-side*(w//2-15)+k*6,y,rng.randrange(8,28),k*4-4)
    for col in range(0,w,16):
        d=island.depth(island.left+col)
        u=x+col
        for row in range(0,d,16):
            v=y+row
            colors=['#68bde7','#508ac7','#4263a0','#354983','#2c376a','#262856','#21244c']
            c=colors[min(6,row//16)]
            rect(img,c,(u,v,16,16))
            polygon(img,colors[min(6,row//16+1)],[(u,v),(u+16,v+16),(u,v+16)])
            for _ in range(5):
                rect(img,rng.choice((DARK,c,colors[max(0,row//16-1)])),(u+rng.randrange(13),v+rng.randrange(12),3,2))
        for k in range(3):
            px=u+rng.randint(1,13)
            h=rng.randint(3,27)
            polygon(img,'#3f77b5',[(px-3,y+d-2),(px+3,y+d-2),(px,y+d+h)])
            line(img,'#a8e8fd',(px-2,y+d),(px,y+d+h))
    for u in range(x-2,x+w,4):
        h=rng.randrange(6,13)
        rect(img,'#b3e4ff',(u,y,5,h))
        rect(img,WHITE,(u,y-1,5,h-4))
        if rng.random()<.14:
            ellipse(img,WHITE,(u-5,y-4,10,7))
    return img


@lru_cache(maxsize=1)
def foreground():
    # The central 600 pixels are opaque from top to bottom at the biome cut.
    img=pg.Surface((1080,288),pg.SRCALPHA)
    rng=Random(17)
    polygon(img,'#182045',[(0,288),(110,119),(155,104),(218,0),(840,0),(928,146),(994,172),(1080,288)])
    for i in range(16):
        x=185+i*46
        y=rng.randint(-116,-19)
        for d in (-1,1):
            width=rng.randint(55,150)
            polygon(img,rng.choice(('#161935','#23274b','#282f59','#313d67')),
                    [(x,y),(x+d*width,288),(x+d*width//3,288)])
            for j in range(6):
                px=x+d*rng.randint(0,width//2)
                py=rng.randrange(288)
                polygon(img,'#495078',[(px,py),(px+9*d,py+38),(px+34*d,py+63)])
    for x in (132,245,371,752,928):
        fir(img,x,326,rng.randint(145,296))
    return img


def weather(img,g):
    if g.biome == 'volcano' and not g.room:
        volcano.embers(img,g)
    if (g.snow and not g.room) or g.room=='summit':
        for i in range(110):
            v=1+i%3
            x=(i*173-g.time*18*v-g.camera_x*.065*v+6*sin(i+g.time))%(img.get_width()+5)
            y=(i*71+g.time*16*v)%(img.get_height()+2)
            rect(img,WHITE if v>1 else '#cedcff',(int(x),int(y),1+(v==3),1+(v==3)))
    if g.wipe>0 and not g.room:
        # Keep the transition moving independently of player speed.
        x=-284+(g.wipe/WIPE-.5)*1592*g.wipe_direction
        scene = {CASTLE: castle.foreground, VOLCANO: volcano.foreground}.get(g.wipe_boundary, foreground)
        img.blit(scene(),(round(x),0))


def shard(img,x,y,vx,vy):
    a=pg.math.Vector2(vx,vy).normalize()
    p=pg.math.Vector2(round(x),round(y))
    d=pg.math.Vector2(-a.y,a.x)
    polygon(img,'#3951c1',[p+8*a,p+5*d,p-13*a,p-5*d])
    polygon(img,'#66efff',[p+6*a,p+3*d,p-10*a,p-3*d])
    line(img,WHITE,p-7*a,p+4*a,2)


@lru_cache(maxsize=24)
def snow_enemy(spitter,facing,pose):
    img=pg.Surface((54,54),pg.SRCALPHA)
    if spitter:
        for i in range(-2,3):
            crystal(img,26+i*4,32,20-abs(i)*4,i*4)
        ellipse(img,DARK,(12,18,29,21))
        ellipse(img,'#6680ca',(14,20,25,17))
        ellipse(img,FROST,(14,19,21,9))
        rect(img,DARK,(22,24,16,6),border_radius=3)
        for x in (25,33):
            rect(img,'#ff747a',(x,25,2,4))
        rect(img,DARK,(30,30,14,7),border_radius=3)
        rect(img,'#81cced',(33,31,10,4))
        rect(img,DARK,(41,31,3,4))
        if pose==1:
            circle(img,'#32daff',(46,33),5)
            circle(img,WHITE,(46,33),3)
    else:
        for d in (-1,1):
            x=27+d*10
            rect(img,DARK,(x-6,36,13,10),border_radius=3)
            rect(img,'#859bd0',(x-4,36,9,7),border_radius=2)
        ellipse(img,DARK,(8,9,38,33))
        ellipse(img,FROST,(10,10,34,30))
        ellipse(img,'#95accd',(17,20,21,18))
        for d in (-1,1):
            x=27+16*d
            y=26 + (3*d if pose==0 else -15 if pose==1 else 0)
            circle(img,DARK,(x,y),10)
            circle(img,WHITE,(x,y),8)
            circle(img,'#657bb3',(x,y+3),5)
            polygon(img,DARK,[(27+6*d,13),(27+17*d,3),(27+13*d,19)])
            polygon(img,'#fbba77',[(27+9*d,12),(27+16*d,5),(27+12*d,16)])
        circle(img,DARK,(28,16),13)
        circle(img,WHITE,(28,16),11)
        ellipse(img,'#465c95',(20,12,19,14))
        for x in (24,33):
            rect(img,'#ffcc5e',(x,16,3,3))
            polygon(img,WHITE,[(x,24),(x+1,19),(x+3,24)])
        for x in (22,28,34):
            polygon(img,WHITE,[(x-3,24),(x,31),(x+4,24)])
    return img if facing==1 else pg.transform.flip(img,True,False)


def mountain(island):
    """Continuous basalt and blue ice beneath each walkable terrace."""
    w = island.right - island.left
    img = pg.Surface((w+144,488),pg.SRCALPHA)
    rng = Random(island.seed)
    x,y = 72,132
    if island.site == 'ridge':
        outer = 1 if island.center > (SUMMIT if island.center > 0 else -SUMMIT) else -1
        fir(img, x+w//2+outer*34, y, rng.randint(55,88))
        for i in range(3):
            crystal(img, x+w//2-outer*(40-i*7), y, 34-i*9, -outer*6)
    rect(img,'#1b214c',(x,y,w,320))
    for u in range(x,x+w,16):
        h=rng.randint(80,229)
        polygon(img,'#364784',[(u,y),(u+16,y),(u+16,y+h),(u,y+h+55)])
        polygon(img,'#253264',[(u,y+12),(u+16,y+78),(u+16,y+h),(u,y+h+40)])
        polygon(img,'#4971ac',[(u,y),(u+16,y+16),(u,y+h//2)])
        h=rng.randrange(22,70)
        polygon(img,'#4eafdf',[(u,y),(u+16,y),(u+5,y+h)])
        polygon(img,'#9bdefb',[(u,y),(u+8,y),(u+5,y+h)])
        polygon(img,'#efffff',[(u,y),(u+4,y),(u+5,y+h//2)])
    for u in range(x,x+w,4):
        rect(img,'#adcff1',(u,y,4,rng.randint(10,15)))
        rect(img,WHITE,(u,y-2,4,rng.randint(8,12)))
    return img


@lru_cache(maxsize=12)
def lich(facing,pose,dark=False,mace=False):
    img=pg.Surface((74,50),pg.SRCALPHA)
    def poly(c,*pts):
        polygon(img,c,pts)
    # Torn cloak, silver visor, violet fire and a spear-like frost blade.
    poly(DARK,(29,19),(45,23),(42,41),(30,36),(17,42),(22,32),(13,35))
    poly('#7743a4',(29,21),(37,27),(22,38),(26,29),(18,32))
    for x in (29,39):
        rect(img,DARK,(x,32,8,10))
        rect(img,'#7984bb',(x+1,36,5,4))
    poly(DARK,(23,22),(49,20),(46,33),(37,39),(26,32))
    poly('#576898',(25,23),(47,22),(43,32),(37,36),(29,31))
    poly('#abbde9',(26,23),(43,23),(37,31))
    poly('#55fcff',(34,26),(40,26),(37,32))
    poly(DARK,(27,12),(37,6),(48,11),(47,23),(38,26),(29,21))
    poly('#7986b8',(29,13),(37,8),(46,12),(46,21),(39,24),(31,20))
    poly('#d9edff',(29,13),(37,8),(35,14))
    for x,d in ((30,-1),(44,1)):
        poly(DARK,(x,20),(x+8*d,10),(x+8*d,2),(x-3*d,13))
        poly('#ad72ff',(x,17),(x+7*d,7),(x-1*d,13))
    rect(img,DARK,(32,15,16,6))
    for x in (36,43):
        rect(img,'#6dffff',(x,17,4,2))
    tip={'warn':(47,1),'rush':(72,28),'patrol':(64,12)}[pose]
    if not mace:
        for c,w in ((DARK,7),('#7792ec',5),('#b5ffff',2)):
            line(img,c,(46,29),tip,w)
        line(img,'#f3bf77',(43,23),(51,33),3)
    circle(img,DARK,(45,29),5)
    circle(img,'#adb5e6',(45,29),3)
    if pose=='warn':
        rect(img,'#ffb045',(37,0,3,6))
    if dark:
        pixels = pg.PixelArray(img)
        for src, dst in ((DARK,'#100d21'),('#7743a4','#431454'),('#7986b8','#3b285f'),
                         ('#7984bb','#4c2863'),('#576898','#301c42'),('#abbde9','#8959cf'),
                         ('#55fcff','#ff2985'),('#6dffff','#ff427e'),('#ad72ff','#ff4dab'),
                         ('#7792ec','#ac36e6'),('#b5ffff','#ffd5fc'),('#d9edff','#b87bff')):
            pixels.replace(pg.Color(src), pg.Color(dst))
        pixels.close()
        poly('#fca32e',(33,10),(37,1),(41,10),(37,13))
        poly('#fff7ab',(36,9),(37,5),(39,9),(37,11))
        for x,y in ((12,27),(18,22),(11,34),(23,19),(8,38)):
            poly('#e153ff',(x,y),(x+2,y-5),(x+3,y+1))
    return img if facing>0 else pg.transform.flip(img,True,False)


@lru_cache(maxsize=1)
def lair():
    backdrop=pg.Surface((512,288))
    sky(backdrop,336,0,0)
    img=pg.transform.scale(backdrop,(ARENA_WIDTH,ARENA_HEIGHT))
    veil=pg.Surface(img.get_size(),pg.SRCALPHA)
    veil.fill((23,17,75,92))
    img.blit(veil,(0,0))
    rng=Random(513)
    for side in (-1,1):
        for i in range(3):
            x=320+side*(301-38*i)
            h=301-i*48
            crystal(img,x,GROUND+4,h,-side*20)
            crystal(img,x+side*15,GROUND+4,h-72,side*16)
        fir(img,320+side*206,GROUND+3,90)
        for i in range(20):
            u=320+side*(160+i*8)
            h=int((i/20)**2*rng.randint(35,178))
            polygon(img,'#223362',[(u-12,0),(u+14,0),(u,h)])
            polygon(img,'#71a3d8',[(u-7,1),(u+7,1),(u,h-8)])
    veil.fill((26,27,84,108))
    img.blit(veil,(0,0))
    rect(img,DARK,(0,GROUND,ARENA_WIDTH,ARENA_HEIGHT-GROUND))
    for x in range(0,ARENA_WIDTH,32):
        rect(img,'#334882',(x+1,GROUND,31,34))
        polygon(img,'#5385b9',[(x,GROUND),(x+31,GROUND),(x+7,GROUND+34)])
        rect(img,'#99daf6',(x,GROUND,32,8))
        rect(img,WHITE,(x,GROUND,32,4))
    return img


def sky_lasers(screen, b, t):
    firing = b.phase == 'laser'
    u = 1 - b.timer / b.duration
    r = b.beam_radius
    for x in b.beams:
        # Frost seals contract as the columns charge. The footprint stays fixed.
        if not firing:
            for d in (-1, 1):
                edge = x + d*r
                for y in range(0, GROUND, 12):
                    line(screen, '#ff91c9', (edge,y), (edge,y+6))
                polygon(screen,'#ff6898',[(edge,GROUND),(edge,GROUND-12),(x,GROUND)])
            line(screen, '#faccff', (x,0), (x,GROUND), 1 + int(2*u))
            ellipse(screen,'#ffb3da',(x-r,GROUND-5,2*r,9),2)
            for i in range(12):
                a = t*6 + i*2.4
                px = x + round((1-u)*30*sin(a))
                py = round(56 + (i*37-160*t)%200)
                rect(screen, '#c2ffff', (px,py,2,3))
        else:
            for half, c in ((r,'#682bc5'),(r-3,'#b359fc'),(r-6,'#38d9ff'),(5,'#c9ffff'),(3,WHITE)):
                rect(screen,c,(x-half,0,2*half,GROUND))
            for i in range(12):
                y = round((t*560+i*49)%GROUND)
                d = -1 if i%2 else 1
                line(screen,WHITE,(x+d*9,y),(x+d*11,y-15))
                age = (u+i/12)%1
                px = round(x+d*(8+23*age))
                py = round(GROUND-4-(25+i%4*6)*sin(pi*age))
                polygon(screen,'#9bffff',[(px-2,py),(px,py-6),(px+2,py),(px,py+4)])
            ellipse(screen,'#65dfff',(x-24,GROUND-5,48,10))
            ellipse(screen,WHITE,(x-16,GROUND-4,32,8))
        radius = 15 if firing else round(26-11*u)
        for k in range(6):
            a = k*pi/3 + t*2
            px, py = round(x+radius*cos(a)), round(39+radius*sin(a))
            line(screen,'#7beeff',(x,39),(px,py),2)
            polygon(screen,WHITE,[(px-3,py),(px,py-5),(px+3,py),(px,py+5)])
        circle(screen,'#c687ff',(x,39),radius,2)
        circle(screen,WHITE,(x,39),7 if firing else round(2+5*u))


def dragon(screen,b,t):
    """A continuous neck and tail, folding wings and a hinged lower jaw."""
    if b.hp:
        for s in b.shards:
            shard(screen,s.x,s.y,s.vx,s.vy)
    if b.hp:
        for x in b.runes:
            r=round(11+14*(1-b.summon_timer))
            for k in range(6):
                a=t*3+pi*k/3
                u,v=round(x+r*cos(a)),round(GROUND-3+5*sin(a))
                line(screen,'#76fcff',(u,v),(u,v-round(42*(1-b.summon_timer))),2)
            ellipse(screen,'#d7ffff',(x-r,GROUND-9,2*r,12),2)
            polygon(screen,'#8e60fb',[(x-8,GROUND-42),(x,GROUND-56),(x+8,GROUND-42),(x,GROUND-28)])
            polygon(screen,'#c4faff',[(x-5,GROUND-42),(x,GROUND-54),(x,GROUND-31)])
    if b.hp and b.phase=='hail':
        for k in range(-2 if b.hp<=b.max_hp//2 else -1,3 if b.hp<=b.max_hp//2 else 2):
            x=int(b.mark+55*k)
            for y in range(60,GROUND,9):
                line(screen,'#ff838a',(x,y),(x,y+3))
            shard(screen,x,45,0,1)
    if b.hp and b.phase=='windup':
        for x in range(20,ARENA_WIDTH-6,14):
            line(screen,'#ffaca4',(x,GROUND-9),(x+7,GROUND-9),2)
    if b.hp and b.phase=='inhale':
        for i in range(13):
            r=41*b.timer/b.duration
            circle(screen,'#6dffff',(int(b.x+b.facing*80+r*cos(i*2.4+t*6)),
                                    int(b.y-4+r*sin(i*2.4+t*6))),2)
    if not b.hp:
        # The dragon breaks into drifting ice, leaving the background untouched.
        f = b.dead_time
        if f < 1.6:
            for i in range(42):
                age = f - (i%7)*.055
                if 0 < age < 1.2:
                    px = round(b.x + sin(i*17)*(48+age*73))
                    py = round(b.y + cos(i*9)*30 - age*(26+i%8*11))
                    r = round((1.2-age)*(2+i%4))
                    if r:
                        polygon(screen, (WHITE,FROST,'#78caff')[i%3],
                                [(px-r,py),(px,py-2*r),(px+r,py),(px,py+2*r)])
        if f >= .85:
            return
    else:
        ellipse(screen,'#495f96',(round(b.x)-62,GROUND-4,124,8))
    img=pg.Surface((310,202),pg.SRCALPHA)
    body,mid,high,edge='#283271','#2961ac','#50b7eb','#b3faff'
    if b.hp<=b.max_hp//2:
        mid,high='#5644c7','#a999ff'
    flying=b.phase in ('climb','hail','windup','swoop','laser_charge','laser')
    flap=sin(t*(7 if flying else 3))
    bob=round(2*sin(t*3))
    def P(x,y):
        return (round(158+x),round(143+y+bob))
    def shape(c,*points):
        polygon(img,c,[P(*p) for p in points])
    def disk(c,x,y,r):
        circle(img,c,P(x,y),r)
    def bar(c,a,z,w):
        line(img,c,P(*a),P(*z),w)
    def blade(a,tip,z):
        # Split each ice blade into a bright edge and a blue shadow facet.
        m=((a[0]+z[0])/2,(a[1]+z[1])/2)
        shape(DARK,a,tip,z)
        shape(high,a,tip,m)
        shape(edge,m,tip,z)
        bar(WHITE,tip,z,2)
    def wing(far):
        lift=flap*(22 if flying else 8)
        shoulder=(-4,-12)
        knuckle=(-35+32*far,-80+lift)
        end=(-133+58*far+10*flap,-48+lift*1.6)
        ribs=[end,(-99+49*far,-23+lift),(-70+35*far,-9+lift*.5),(-40+23*far,4),shoulder]
        for j in range(4):
            a,c=ribs[j],ribs[j+1]
            notch=((a[0]+c[0])/2+5,(a[1]+c[1])/2-21)
            shape('#263567' if far else '#314497',knuckle,a,notch,c)
            shape('#4167a9' if far else '#528aec',knuckle,a,notch)
            shape('#708ac7' if far else '#9feaff',knuckle,a,(notch[0]-5,notch[1]))
            bar(DARK,knuckle,a,4)
            bar(high,knuckle,a,2)
            if not far:
                blade((a[0]-5,a[1]-11),(a[0]-11,a[1]+12),(a[0]+5,a[1]-7))
        for a,z in [(shoulder,knuckle),(knuckle,end)]:
            bar(DARK,a,z,10)
            bar(mid,a,z,7)
            bar(edge,(a[0],a[1]-3),(z[0],z[1]-3),2)
        kx,ky=knuckle
        blade((kx-12,ky+2),(kx-22,ky-22),(kx+2,ky+6))
        blade((kx-6,ky+1),(kx+9,ky-28),(kx+8,ky+8))
    wing(1)
    # Sample both contours of one bending, tapered silhouette.
    def tail(i, offset):
        u=i/40
        y=6+14*sin(4.4*u)-22*u*u+sin(3*t-5*u)*u*11
        return -18-120*u, y+offset*(18-15*u)
    def ribbon(color,top,bottom):
        shape(color, *[tail(i,top) for i in range(41)],
              *[tail(i,bottom) for i in reversed(range(41))])
    ribbon(DARK,-1.15,1.15)
    for i in range(8,38,5):
        x,y=tail(i,-.85)
        shape(DARK,tail(i-3,-.74),(x-10,y-17),tail(i+2,-.68))
        shape(edge,tail(i-2,-.74),(x-8,y-13),tail(i+1,-.68))
    ribbon(mid,-.96,.97)
    ribbon(high,-.78,-.13)
    ribbon(edge,-.76,-.60)
    ribbon(body,.43,.92)
    x,y=tail(40,0)
    shape(DARK,(x+8,y+5),(x-6,y+4),(x-16,y-20),(x+5,y-7))
    shape(edge,(x+7,y+3),(x-5,y+2),(x-13,y-16),(x+3,y-6))
    shape(WHITE,(x-13,y-16),(x+3,y-6),(x+6,y+2))
    for x in (-19,21):
        foot=39 if not flying else 26+int(flap*4)
        bar(DARK,(x,5),(x-4,foot),17)
        bar(mid,(x,5),(x-4,foot),12)
        disk(body,x-3,foot,8)
        for k in range(3):
            u=x-6+k*5
            shape(WHITE,(u,foot),(u+8,foot+7),(u,foot+6))
    # Faceted breastplate over the folded legs.
    shape(DARK,(-46,-5),(-29,-28),(20,-30),(40,-10),(26,21),(2,30),(-29,20))
    shape(mid,(-43,-5),(-28,-26),(18,-28),(37,-10),(24,18),(1,27),(-28,18))
    shape(high,(-43,-5),(-25,-22),(10,-21),(7,15),(-27,16))
    shape(FROST,(-27,5),(12,2),(5,26),(-19,20))
    for x in (-22,-14,-6):
        bar('#70a8d7',(x+4,8),(x,19),2)
    for x in (-40,-27,-14):
        blade((x-3,4),(x-14,18),(x+10,1))
    # Bend the neck between fixed shoulder and jaw anchors. The throat
    # expands on the inhale without moving the mouth away from the ice shots.
    breath = 0
    if b.phase == 'inhale':
        breath = 1 - b.timer/b.duration
    elif b.phase == 'breath':
        breath = b.timer/b.duration
    bend = 2*sin(t*3) - 6*breath
    def neck(i, depth):
        u = i/24
        f = u*u*(3-2*u)
        arc = 4*u*(1-u)
        x = 46*u + depth*12*u + arc*(bend+depth*10*breath)
        back = -23 - 13*f - 5*arc
        throat = 26 - 30*f + 3*arc
        return x, back + depth*(throat-back)
    def band(color, a, z):
        shape(color, *[neck(i,a) for i in range(25)],
              *[neck(i,z) for i in reversed(range(25))])
    for i in (4,10,16):
        x,y=neck(i,0)
        blade(neck(i-4,.18),(x-15,y-23),neck(i+4,.12))
    band(DARK,-.05,1.06)
    band(mid,0,1)
    band(high,.05,.38)
    band(edge,.06,.12)
    band('#81d7f3',.57,1)
    band(FROST,.61,.98)
    wing(0)
    for j in range(9):
        x=-19+(j%5)*7
        y=-5+6*(j//5)
        shape(edge,(x-3,y),(x+3,y),(x,y+3))
    # Swept horns and chiseled muzzle
    blade((34,-18),(-1,-65),(54,-31))
    blade((43,-29),(35,-66),(63,-25))
    blade((54,-27),(62,-51),(67,-18))
    shape(DARK,(29,-29),(43,-40),(58,-36),(71,-22),(58,2),(34,6),(44,-7))
    shape(mid,(28,-25),(44,-37),(57,-33),(68,-22),(56,-1),(39,2),(46,-9))
    shape(high,(29,-21),(14,-36),(42,-29),(54,-16),(27,-6))
    blade((43,-19),(7,-42),(32,-13))
    blade((39,-11),(14,-17),(31,-5))
    gap=10 if b.phase in ('inhale','breath','swoop','laser_charge','laser') else 1
    shape(DARK,(50,-14),(84,-10),(78,3+gap),(52,6+gap))
    shape('#81295b',(55,-10),(81,-8),(76,gap),(57,1+gap))
    shape(edge,(53,0),(79,-2+gap),(77,2+gap),(53,4+gap))
    for x in (60,68,76):
        shape(WHITE,(x,1+gap),(x+3,-6+gap),(x+5,gap))
    shape(DARK,(46,-25),(82,-21),(88,-10),(81,-5),(49,-8))
    shape(high,(49,-23),(80,-19),(83,-12),(78,-8),(52,-11))
    for x in (58,66,74):
        shape(WHITE,(x,-10),(x+4,-3),(x+6,-9))
    disk(DARK,78,-16,2)
    shape(DARK,(40,-31),(65,-24),(58,-14),(45,-16))
    shape('#ff536c',(44,-26),(60,-22),(56,-17),(48,-19))
    bar('#ffeb8b',(49,-22),(56,-20),2)
    bar(edge,(37,-32),(60,-25),4)
    blade((47,-33),(51,-52),(58,-29))
    if b.facing<0:
        img=pg.transform.flip(img,True,False)
    if t-b.hit<.055:
        img.fill((102,85,54,0),special_flags=pg.BLEND_RGB_ADD)
    if not b.hp:
        img.fill((255,255,255,max(0,255-int(b.dead_time*300))),special_flags=pg.BLEND_RGBA_MULT)
    screen.blit(img,(round(b.x)-(151 if b.facing<0 else 158),round(b.y)-143))
    if b.hp and b.beams:
        sky_lasers(screen, b, t)
