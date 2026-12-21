"""Dark Castle skyline, foreground towers, and the old chain bridge."""
from functools import lru_cache
from math import sin, cos, pi
from random import Random
import pygame as pg
from pygame.draw import circle, line, polygon, rect

INK = '#100d23'
GOLD = '#ffcb75'


def spire(img, x, y, w, bend, wall, roof, light):
    """The spire tip bends back over the steep side of the roof."""
    tip = x + bend
    h = w*3
    rect(img, wall, (x-w,y,2*w,288-y))
    rect(img, roof, (x+w//3,y,w*2//3+1,288-y))
    polygon(img,roof,[(x-w-4,y),(x-w//2,y-w),(x+bend//3,y-2*w),
                      (tip,y-h),(x+bend//3+w//2,y-2*w),(x+w,y-w//2),(x+w+5,y)])
    polygon(img,wall,[(x-w-2,y-2),(x-w//2,y-w),(tip,y-h),(x-w//6,y-3)])
    line(img,roof,(tip,y-h),(tip,y-h-w//2))
    if w >= 11:
        fy=y-h-w//2
        polygon(img,light,[(tip,fy),(tip+w,fy-2),(tip+w*2,fy+1),(tip+w,fy+2),(tip,fy+5)])
    for u in (-w//2, 0, w//2):
        for v in range(y+5, min(228,y+w*4), w+5):
            if (v+u)%5:
                rect(img,light,(x+u,v,max(1,w//6),max(3,w//2)))
    rect(img,roof,(x-w-2,y+1,w*2+4,2))


@lru_cache(maxsize=1)
def night():
    img=pg.Surface((512,288))
    stops=[(0,'#1b133e'),(59,'#54337f'),(113,'#bb6fbc'),(165,'#ffb4bc'),
           (225,'#9361ac'),(287,'#35255c')]
    for (a,c),(b,d) in zip(stops,stops[1:]):
        for y in range(a,b+1):
            line(img,pg.Color(c).lerp(d,(y-a)/(b-a)),(0,y),(511,y))
    rng=Random(58)
    for _ in range(132):
        x,y=rng.randrange(512),rng.randrange(110)
        r=rng.choice([0,0,0,0,1,2])
        line(img,'#ffddff',(x,y-r),(x,y+r))
        line(img,'#f1bcfd',(x-r,y),(x+r,y))
    # A thin halo and drifting streaks of cloud around the moon.
    glow=pg.Surface((144,144),pg.SRCALPHA)
    for r in range(72,28,-1):
        circle(glow,(255,184,235,round((72-r)*2.6)),(72,72),r)
    img.blit(glow,(285,-7))
    circle(img,'#ffc1db',(357,65),33)
    circle(img,'#fff2dc',(357,65),31)
    for x,y,r in [(339,55,5),(345,47,3),(370,79,8),(380,70,3),(361,86,3)]:
        circle(img,'#ffe2dc',(x,y),r)
    for _ in range(24):
        x,y=rng.randrange(555),rng.randrange(62,157)
        polygon(img,'#d68ec4' if y>95 else '#a66ab4',[(x-90,y),(x-25,y-2),(x,y)])
    return img


@lru_cache(maxsize=2)
def skyline(near):
    img=pg.Surface((768,320),pg.SRCALPHA)
    rng=Random(6+near)
    wall,roof,light = (('#443068','#342354','#f594bc') if near else
                       ('#91569e','#764992','#ffbdc4'))
    if near:
        for x in range(0,768,96):
            rect(img,roof,(x,169,96,135))
            # Hollow pointed arches between the piers.
            polygon(img,(0,0,0,0),[(x+10,308),(x+10,222),(x+18,202),(x+48,184),
                                   (x+78,202),(x+86,222),(x+86,308)])
            rect(img,wall,(x,170,96,5))
            for u in range(0,96,8):
                rect(img,roof,(x+u,165,5,5))
    else:
        rect(img,wall,(0,144,768,176))
    for x in range(36,755,128 if near else 64):
        y=rng.randint(106,165) if near else rng.randint(89,143)
        w=rng.randint(13,20) if near else rng.randint(6,13)
        for side in (-1,1):
            spire(img,x+side*(w+6),y+18,w//2,-side*7,wall,roof,light)
        spire(img,x,y,w,rng.choice([-w,w]),wall,roof,light)
    return img


def sky(img,cx,cy,t):
    img.blit(night(),(0,0))
    for layer,speed in enumerate((.105,.245)):
        x=round(-cx*speed)%768
        for offset in (x-768,x):
            img.blit(skyline(layer),(offset,-10-round(cy*speed)))
    for i in range(8):
        x=round((i*73+25*t-cx*.08)%540)-12
        y=round(47+i*7+6*sin(2*t+i))
        v=round(3*sin(13*t+i))
        for d in (-1,1):
            polygon(img,'#281639',[(x,y+2),(x+d*3,y+v-2),(x+d*6,y+v),(x+d*3,y+v)])
    for i in range(28):
        x=round((i*67-cx*.5+sin(i+t)*7)%512)
        y=round((i*93-12*t)%288)
        rect(img,'#ffc3fb',(x,y,1,2))


@lru_cache(maxsize=24)
def island(tile):
    w=tile.right-tile.left
    img=pg.Surface((w+144,310),pg.SRCALPHA)
    rng=Random(tile.seed)
    for i in range(0,w,16):
        x=72+i
        h=tile.depth(tile.left+i)
        rect(img,INK,(x,132,16,h))
        for y in range(140,132+h,8):
            color=rng.choice(('#29203f','#211c39','#352653','#282044'))
            rect(img,color,(x,y,15,7))
            line(img,'#473565',(x+1,y),(x+10,y))
        if i%48==16:
            y=132+h
            polygon(img,INK,[(x,y),(x+16,y),(x+8,y+19)])
            polygon(img,'#493264',[(x+1,y),(x+7,y),(x+8,y+14)])
        if i%80==32:
            # Split crimson pennants with a diamond crest.
            for c,b in [(INK,0),('#9f2d62',2),('#561942',4)]:
                polygon(img,c,[(x-2+b,140),(x+18-b,140),(x+18-b,182-b),
                               (x+8,173-b),(x-2+b,182-b)])
            polygon(img,GOLD,[(x+8,146),(x+11,154),(x+8,162),(x+5,154)],1)
        rect(img,'#7463a0',(x,132,15,6))
        rect(img,'#d4b8ff',(x,132,15,2))
        rect(img,'#493965',(x+2,136,13,2))
        rect(img,'#ad7a91',(x,139,16,1))
    for x in (80,64+w):
        rect(img,INK,(x-3,106,7,26))
        rect(img,'#72537b',(x-2,108,2,23))
        polygon(img,INK,[(x-7,112),(x,98),(x+7,112)])
        rect(img,INK,(x-5,110,11,12))
        rect(img,'#e67951',(x-3,110,7,9))
        rect(img,'#fff3a8',(x-2,110,5,7))
        line(img,INK,(x-4,115),(x+4,115))
        rect(img,GOLD,(x-5,120,11,1))
    return img


@lru_cache(maxsize=1)
def foreground():
    img=pg.Surface((1080,288),pg.SRCALPHA)
    for side in (-1,1):
        for a,y,w in [(28,223,19),(80,158,29),(160,132,34),(224,192,42),(277,94,50)]:
            x=540+side*(540-a)
            spire(img,x,y,w,side*w,'#402063','#1b1038','#ffac67')
            for k in range(3):
                rect(img,'#8452a0',(x-w-3,y+2+k*5,2*w+6,2))
    rect(img,INK,(270,0,540,288))
    rng=Random(333)
    for y in range(0,288,18):
        for x in range(270-(y%36),810,36):
            rect(img,rng.choice(('#1a102f','#211438','#261842')),(x,y,34,16))
    for x in range(300,805,96):
        polygon(img,'#492466',[(x-30,186),(x-30,97),(x,43),(x+30,97),(x+30,186)])
        for k in (-1,0,1):
            a=x+k*16
            b=74+28*abs(k)
            polygon(img,INK,[(a-8,180),(a-8,b+16),(a,b),(a+8,b+16),(a+8,180)])
            for j in range(b+20,177,14):
                rect(img,'#f68274' if j>145 else '#b94983',(a-5,j,10,11))
        for y in (182,190):
            rect(img,'#724195',(x-34,y,68,4))
    return img


def draw_bridge(img,bridge,dx,dy):
    x,y=bridge.deck.left+dx,bridge.deck.top+dy
    w=bridge.deck.right-bridge.deck.left
    if x>530 or x+w < -18:
        return
    age=bridge.age
    broken=bridge.state=='broken'
    shaking=bridge.state=='cracking'
    for i in range(0,w,4):
        u=i/w
        if broken and min(i,w-i)>20:
            continue
        sag=round(min(i,w-i)*1.8) if broken else round(44*u*(1-u))
        a=x+i
        b=y-16+sag
        rect(img,INK,(a,b,5,4))
        line(img,'#afa4c6',(a,b),(a+3,b))
        if i%12==0 and not broken:
            line(img,INK,(a,b+3),(a,y))
    if broken and age>.9:
        return
    for i in range(w//12):
        plank=pg.Surface((12,10),pg.SRCALPHA)
        plank.fill(INK)
        rect(plank,'#a85e49',(0,1,11,6))
        rect(plank,'#ff7041' if shaking else '#ffcf83',(0,0,11,2))
        rect(plank,'#68364a',(2,5,9,2))
        circle(plank,INK,(5,3),1)
        a,b=x+6+12*i,y+5
        if shaking:
            b+=round(3*sin(43*age+2*i))
        if broken:
            a+=round((i-6)*age*9)
            b+=round(490*age**2-(i*41%130)*age)
            plank=pg.transform.rotate(plank,(i%5-2)*age*220)
        img.blit(plank,plank.get_rect(center=(a,b)))


def draw_shield(img,enemy,x,y,t):
    x+=enemy.facing*9
    y+=4
    if enemy.shield:
        for color,r in [(INK,9),(GOLD,7),('#185672',5)]:
            polygon(img,color,[(x-r,y-r),(x,y-r-3),(x+r,y-r),(x+r,y+4),
                               (x,y+r+5),(x-r,y+4)])
        polygon(img,'#79ffed',[(x,y-6),(x+3,y),(x,y+7),(x-3,y)])
    elif t-enemy.blocked_at<.35:
        u=(t-enemy.blocked_at)/.35
        for i in range(9):
            a=i*2*pi/9
            rect(img,GOLD if i%2 else '#79ffed',
                 (x+round(26*u*cos(a)),y+round(26*u*sin(a)+12*u*u),3,3))


def draw_mace(img, enemy, x, y):
    d = enemy.facing
    x, y = x+8*d, y+4
    angle = -.72
    if enemy.phase == 'raise':
        angle -= 1.16*(1-enemy.timer/enemy.windup)
        polygon(img,'#ffb045',[(x-3,y-43),(x+3,y-43),(x,y-34)])
        circle(img,GOLD,(x,y-31),1)
    elif enemy.phase == 'smash':
        angle = .05 - 1.93*max(0, 2*enemy.timer/enemy.swing-1)
        if enemy.timer < enemy.swing*.55:
            for i in range(5):
                a = x+d*(12+i*8)
                polygon(img,'#ff9b48',[(a-5,y+12),(a+d*5,y-3-i%2*6),(a+4,y+12)])
    a,b = x+round(d*36*cos(angle)), y+round(36*sin(angle))
    for c,w in ((INK,6),('#ad6347',4),(GOLD,1)):
        line(img,c,(x,y),(a,b),w)
    for i in range(8):
        u,v = cos(i*pi/4),sin(i*pi/4)
        polygon(img,'#f2cd96',[(a+7*u+4*v,b+7*v-4*u),(a+14*u,b+14*v),
                               (a+7*u-4*v,b+7*v+4*u)])
    for c,r in ((INK,10),('#795687',8),('#382746',6),('#ff7336',4),('#fff695',2)):
        circle(img,c,(a,b),r)


def draw_shell(img, shot, dx, dy):
    tip = round(shot.x)+dx,round(shot.y)+dy
    for c,w,t in (('#451146',8,.055),('#e31e64',6,.05),('#ff8642',4,.044),('#ffffc5',2,.035)):
        tail = tip[0]-round(shot.vx*t),tip[1]-round(shot.vy*t)
        line(img,c,tail,tip,w)
    circle(img,'#fffada',tip,4)


def bot_meter(img, bot, x, y, time):
    """Segmented armor, delayed damage trail and six individual chamber lights."""
    if not 0 <= x < img.get_width():
        return
    x = max(40, min(img.get_width()-38, x))
    y = max(14,y-61)
    low = bot.hp <= bot.max_hp*.25
    hot = '#ff873b' if low else '#ff3162'
    polygon(img,INK,[(x-39,y),(x-32,y-7),(x-22,y-5),(x+31,y-5),
                     (x+37,y),(x+29,y+6),(x-26,y+6),(x-32,y+8)])
    line(img,'#8796c6',(x-24,y-5),(x+30,y-5))
    line(img,'#5b4577',(x-25,y+4),(x+30,y+4))
    rect(img,'#451b41',(x-25,y-3,54,6))
    rect(img,'#ffb549',(x-25,y-3,round(54*bot.trail_hp/bot.max_hp),6))
    width = max(1,round(54*bot.hp/bot.max_hp))
    rect(img,hot,(x-25,y-3,width,6))
    rect(img,'#ffbfbb',(x-25,y-3,width,1))
    rect(img,'#af1c46',(x-25,y+1,width,2))
    for k in range(1,6):
        line(img,INK,(x-25+9*k,y-3),(x-27+9*k,y+2))
    for r,c in ((6,'#a4a7d7'),(5,INK),(3,hot)):
        polygon(img,c,[(x-32-r,y),(x-32,y-r),(x-32+r,y),(x-32,y+r)])
    if not low or sin(time*19)>0:
        rect(img,'#fffada',(x-33,y-1,3,3))
    # Separate blue shield rail above the red health segments.
    rect(img,INK,(x-27,y-12,58,7),border_radius=2)
    rect(img,'#172e56',(x-25,y-10,54,4))
    if bot.barrier:
        charge = max(1,round(54*bot.barrier/bot.max_barrier))
        rect(img,'#197aff',(x-25,y-10,charge,4))
        rect(img,'#79efff',(x-25,y-10,charge,1))
        rect(img,'#d7ffff',(x-26+charge,y-10,1,4))
        for u in (-7,11):
            line(img,INK,(x+u,y-10),(x+u-1,y-7))
    if bot.phase in ('aim','burst','reload'):
        rect(img,INK,(x-18,y+5,37,5),border_radius=2)
        for k in range(bot.burst_size):
            color = '#ffcf63' if k<bot.rounds else '#523450'
            rect(img,color,(x-16+k*6,y+6,4,2))


def targeting_line(img, bot, dx, dy):
    if bot.phase != 'aim':
        return
    x,y = bot.cannon
    ux,uy = bot.aim
    locked = bot.timer<=bot.lock_time
    for i in range(47,365,10 if locked else 16):
        pos = round(x+dx+ux*i),round(y+dy+uy*i)
        line(img,'#ffcf70' if locked else '#ff5871',pos,
             (pos[0]+round(ux*4),pos[1]+round(uy*4)))


def corrupt_bot(bot, time, parts=None):
    """Draw in local right-facing coordinates, then mirror the whole rig."""
    img = pg.Surface((144,144),pg.SRCALPHA)
    steel, mid, light = '#232339', '#475075', '#98b7cf'
    edge, hot, red = '#d6ffff', '#ff445d', '#a3174b'
    d = bot.facing
    def box(c,x,y,w,h):
        rect(img,c,(72+x,72+y,w,h))
    def plate(c,*points):
        polygon(img,c,[(72+x,72+y) for x,y in points])
    def hub(x,y,r):
        for color,size in ((INK,r),(mid,r-2),(steel,r-3),(GOLD,1)):
            circle(img,color,(72+x,72+y),size)

    def piston(a,b):
        for c,w in ((INK,8),(mid,5),(light,2)):
            line(img,c,(72+a[0],72+a[1]),(72+b[0],72+b[1]),w)

    # Keep planted feet on the bank while the suspension compresses.
    run = bot.phase == 'run'
    air = bot.phase == 'leap'
    cycle = bot.stride
    tuck = sin(pi*bot.jump_progress) if air else 0
    bob = 0
    if run:
        bob = round(-3*abs(sin(cycle)))
    elif bot.phase == 'spring':
        bob = round(5*(1-bot.timer/.11))
    elif bot.phase == 'land':
        bob = round(5*sin(pi*bot.timer/.12))
    for side in (-1,1):
        hip = (side*6,bob)
        x,y = side*10,12
        if run:
            x = round(side*(3+15*sin(cycle)))
            y -= round(8*max(0,side*cos(cycle)))
        elif air:
            x += round(side*7*tuck)
            y -= round((7+side*3)*tuck)
        knee = ((x+hip[0])//2+5, (bob+y)//2-round(tuck*5))
        piston(hip,knee)
        piston(knee,(x,y))
        hub(*knee,5)
        box('#44e2e7',knee[0]-2,knee[1]-1,4,2)
        box(INK,x-6,y-2,15,7)
        box(mid,x-4,y-1,10,4)
        box(light,x+1,y,6,2)
        box(steel,x-5,y+2,13,2)

    # Move the upper body as a unit, independently of the feet and wrist.
    body = pg.Surface(img.get_size(),pg.SRCALPHA)
    legs, img = img, body
    # Twin turbine housings with exhaust angled against the jump.
    for x,y in ((-27,-16),(-20,-12)):
        if bot.thrust:
            length = round((33+4*sin(54*time+x))*bot.thrust)
            for c,w,l in (('#2541bd',6,length+5),('#14ceff',4,length),('#ebffff',2,length*2//3)):
                plate(c,(x-w,y),(x+w,y),(x-l//3,y+l))
            for i in range(3):
                u = (time*3+i/3)%1
                box('#80edff',x-round(u*14)+i*2-3,y+round(u*length)+6,2,3)
        box(INK,x-5,y-14,11,16)
        box(mid,x-4,y-12,8,11)
        box(light,x-4,y-11,2,8)
        box(steel,x-2,y-9,6,6)
        for v in (-8,-5):
            box('#67faff' if bot.barrier else hot,x-1,y+v,4,1)
        box(INK,x-5,y-2,11,4)
        box('#67faff' if bot.thrust else light,x-4,y,9,2)

    if parts is not None:
        parts.append(body)
        body = img = pg.Surface((144,144),pg.SRCALPHA)
    # Shoulder cannon with recoil, cooling slots and a pulsing muzzle.
    ux,uy = bot.aim
    ux *= d
    recoil = round(7*(bot.recoil/bot.interval)**2)
    def gun(u,v=0):
        return 60+round((u-recoil)*ux-v*uy),39+round((u-recoil)*uy+v*ux)
    def barrel(c,a,b,r):
        polygon(img,c,[gun(a,-r),gun(b,-r),gun(b,r),gun(a,r)])
    barrel(INK,0,36,6)
    barrel(mid,1,35,4)
    line(img,light,gun(0,-4),gun(35,-4),2)
    line(img,steel,gun(0,2),gun(34,2),3)
    for u in (11,15,19,23):
        line(img,INK,gun(u,-2),gun(u,2),2)
        line(img,hot if bot.phase=='aim' else GOLD,gun(u,-2),gun(u,0))
    barrel(INK,27,36,7)
    barrel(light,29,33,5)
    barrel(steel,30,32,4)
    hub(-12,-33,9)
    if bot.phase=='aim':
        r=round(4+2*sin(34*time))
        circle(img,'#ff5533',gun(37),r+1)
        circle(img,'#fff6aa',gun(37),r-1)
        line(img,GOLD,gun(37,-r-3),gun(37,r+3))
    elif recoil:
        for color,size in (('#ff3857',10),('#fff9a4',6)):
            polygon(img,color,[gun(36,-size),gun(40+size*2),gun(36,size)])
        for k in (-1,1):
            line(img,GOLD,gun(37,6*k),gun(45,(15-recoil)*k),2)
    if bot.phase=='reload':
        # The hot spent casing arcs out behind the shoulder.
        u = 1-bot.timer/.38
        casing = (round(56-24*u),round(39-60*u+95*u*u))
        line(img,GOLD,casing,(casing[0]+round(5*cos(u*12)),casing[1]+round(5*sin(u*12))),3)

    if parts is not None:
        parts.append(body)
        body = img = pg.Surface((144,144),pg.SRCALPHA)
    # Bevelled breastplate, exposed core, asymmetrical pauldron and slit visor.
    plate(INK,(-17,-18),(13,-19),(17,-9),(9,5),(-9,5),(-17,-5))
    plate(mid,(-14,-15),(12,-16),(13,-9),(7,2),(-7,2))
    plate(light,(-13,-15),(12,-16),(5,-9),(-3,-8))
    plate(steel,(-9,-7),(3,-11),(12,-7),(6,2),(-4,1))
    for r,c in ((7,INK),(5,red),(3,hot),(1,edge)):
        plate(c,(2,-5-r),(2+r,-5),(2,-5+r),(2-r,-5))
    plate(INK,(-22,-7),(-20,-18),(-11,-23),(-4,-18),(-6,-6),(-15,-2))
    plate(mid,(-20,-9),(-18,-17),(-11,-20),(-6,-17),(-9,-8))
    plate(light,(-18,-17),(-11,-20),(-6,-17),(-14,-16),(-19,-11))
    for x in (-17,-13):
        box(GOLD,x,-13,2,4)
    pump = round(9*sin(cycle)) if run else round(7*tuck)
    if bot.phase in ('burst','aim'):
        pump = -8+recoil
    elbow = (-18-pump//2,-5)
    fist = (-14-pump,2-abs(pump)//2)
    piston((-13,-13),elbow)
    piston(elbow,fist)
    hub(*elbow,5)
    box(INK,fist[0]-5,fist[1]-2,11,8)
    for x in (-4,-1,2):
        box(mid,fist[0]+x,fist[1],2,4)
    if parts is not None:
        parts.append(body)
        body = img = pg.Surface((144,144),pg.SRCALPHA)
    plate(INK,(-7,-23),(1,-29),(13,-28),(17,-18),(12,-11),(0,-10),(-6,-14))
    plate(mid,(-4,-22),(2,-27),(11,-26),(15,-20),(2,-19))
    plate(light,(-4,-22),(2,-27),(11,-26),(4,-25),(1,-22))
    plate(INK,(-5,-19),(16,-22),(13,-15),(1,-14))
    plate(hot,(-1,-18),(15,-20),(11,-17),(4,-16))
    box('#ffefbb',8,-19,4,2)
    for x in (4,7,10):
        box(mid,x,-14,2,2)
    if parts is not None:
        parts.extend((body,legs))
        img = pg.Surface((144,144),pg.SRCALPHA)
    else:
        img = legs
        img.blit(body,(0,bob))
    wx,wy = map(round,bot.wrist)
    elbow = (wx-5,wy+5)
    piston((12,-10+bob),elbow)
    hub(12,-10+bob,6)
    piston(elbow,(wx,wy))
    hub(*elbow,5)

    # Curved cutting rail. Teeth travel along the outer edge as the motor revs.
    def blade(u,v):
        x,y = bot.blade_point(u,v)
        return 72+round(x*d),72+round(y)
    def rail(c,*points):
        polygon(img,c,[blade(*p) for p in points])
    active = bot.phase in ('rev','cut')
    glow = hot if active else '#43efec'
    if bot.phase=='cut':
        for r in (38,45,49):
            angle=bot.blade_angle-.18
            pts=[(72+wx+round(r*cos(angle-i*.06)),72+wy+round(r*sin(angle-i*.06))) for i in range(10)]
            pg.draw.lines(img,'#ffad76' if r==45 else hot,False,pts,2)
    rail(INK,(0,-5),(26,-5),(37,-8),(47,-16),(45,-4),(37,4),(27,8),(3,7))
    rail(mid,(4,-3),(26,-3),(38,-6),(44,-11),(42,-4),(34,3),(25,6),(4,5))
    rail(light,(5,-3),(27,-3),(38,-6),(44,-11),(39,-4),(27,0),(5,0))
    rail(steel,(5,-1),(27,-1),(39,-4),(32,2),(5,4))
    pg.draw.lines(img,glow,False,[blade(6,1),blade(25,1),blade(34,-1),blade(40,-5)],2)
    for i in range(8):
        u=5+(i*5+int(time*(65 if active else 12)))%40
        v=6-max(0,u-26)**2/30
        rail(INK,(u-3,v),(u+3,v-1),(u+1,v+6))
        rail(edge if not active else GOLD,(u-2,v),(u+2,v-1),(u+1,v+4))
    hub(wx,wy,6)
    box(glow,wx-2,wy-2,5,4)
    if parts is not None:
        parts.append(img)
        return
    age = time-bot.shattered_at
    if 0 <= age < .36:
        for i in range(12):
            angle = i*pi/6
            radius = 23+age*72
            x = round(radius*cos(angle))
            y = round(radius*sin(angle)+age**2*65)-7
            plate('#93faff' if i%2 else '#308fff',(x,y),(x+3,y-5),(x+4,y+2))
    elif bot.barrier and time-bot.hit < .14:
        points = [(72+round(31*cos(i*pi/4)),64+round(34*sin(i*pi/4))) for i in range(8)]
        pg.draw.lines(img,'#61eaff',True,points,2)
    return img if d>0 else pg.transform.flip(img,True,False)


def draw_wreck(img, wreck, dx, dy):
    """Separate the actual jetpack, cannon, torso, helmet, legs and blade."""
    x,y = round(wreck.x)+dx,round(wreck.y)+dy
    if not -160<x<672:
        return
    d = wreck.bot.facing
    t = wreck.age
    u = t-wreck.blast
    if not hasattr(wreck,'pieces'):
        layers = []
        corrupt_bot(wreck.bot,0,layers)
        wreck.pieces = []
        for layer in layers:
            bounds = layer.get_bounding_rect()
            piece = layer.subsurface(bounds).copy()
            if d<0:
                piece = pg.transform.flip(piece,True,False)
            wreck.pieces.append((piece,d*(bounds.centerx-72),bounds.centery-72))

    # The knees buckle, the cannon sags and the turbines sputter out.
    slump = min(1,t/.36)
    shake = round(sin(t*97)*2) if u<0 else 0
    if t<.31 and int(t*35)%3:
        a = x-26*d+shake
        polygon(img,'#3dbbff',[(a-5,y-12),(a+5,y-12),(a-d*8,y+round(21-60*t))])
        line(img,'#dbffff',(a,y-12),(a-d*4,y+1),3)
    # Local launch velocities, spin and pre-blast tilt for each assembly.
    motion = [(-108,-99,440,14),(-68,-170,-330,-27),(15,-55,170,9),
              (52,-190,370,-18),(-28,-28,-150,0),(128,-123,-430,-24)]
    for i,((piece,ox,oy),(vx,vy,spin,tilt)) in enumerate(zip(wreck.pieces,motion)):
        b = max(0,u)
        px = x+ox+shake+d*round(vx*b)
        py = y+oy+round((0 if i==4 else 8)*slump+vy*b+350*b*b)
        angle = d*(tilt*slump+spin*b)
        if wreck.grounded and u>0 and wreck.bot.home.left<=px-dx<wreck.bot.home.right:
            floor = y+17-piece.get_height()//2
            if py>floor:
                py = floor-round(7*abs(sin(b*18))*max(0,1-b))
        rotated = pg.transform.rotate(piece,angle)
        if u>.55:
            rotated.set_alpha(max(0,round(255*(.93-u)/.38)))
        img.blit(rotated,rotated.get_rect(center=(px,py)))
    if u<0:
        r = 3+round(9*(t/wreck.blast)**3)
        for i in range(5):
            a = i*2*pi/5+round(t*23)
            p = (x+round(18*cos(a)),y+round(18*sin(a)))
            pg.draw.lines(img,'#61eeff',False,[(x,y),(p[0],y-6),p])
        circle(img,'#ff4535',(x,y),r+2)
        circle(img,'#fffed3',(x,y),r)
        return

    # The shock ring expands faster than the smoke and incandescent fragments.
    if u<.24:
        circle(img,'#ffedab',(x,y),round(10+220*u),max(1,4-int(16*u)))
    for i in range(9):
        a = i*2.4
        v = u-i*.014
        if not 0<=v<.73:
            continue
        cx = x+round(cos(a)*(10+v*42))
        cy = y+round(sin(a)*(9+v*21)-v*42)
        r = round((12+i%5)*min(1,v*16)*(1-v/.73))
        circle(img,'#352743',(cx,cy),r)
        circle(img,'#64426a',(cx-1,cy-2),max(0,r-2))
        if v<.32:
            circle(img,'#ff622a',(cx,cy),r)
            circle(img,'#ffda56',(cx,cy),round(r*.75))
    if u<.2:
        circle(img,'#ffffdf',(x,y),round(23*(1-u/.2)))
    for i in range(26):
        if u>.38+(i%6)*.08:
            continue
        a = i*2.4
        vx,vy = cos(a)*(80+i%7*24),sin(a)*118-85
        pos = x+round(vx*u), y+round(vy*u+210*u*u)
        line(img,'#73faff' if i%4==0 else GOLD,pos,
             (pos[0]-round(vx*.04),pos[1]-round((vy+420*u)*.04)),2)
