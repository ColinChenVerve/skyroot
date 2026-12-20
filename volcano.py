"""Parallax volcanic landscape, basalt terrain and fire creature sprites."""
from functools import lru_cache
from math import sin, cos, pi
from random import Random
import pygame as pg
from pygame.draw import circle, polygon, rect, line, lines, ellipse

INK = '#21142f'
LAVA = '#ff4f21'
GOLD = '#ffb536'
HOT = '#fffba6'


@lru_cache(maxsize=1)
def horizon():
    img = pg.Surface((512,288))
    rng = Random(77)
    stops = [(0,'#2c214d'),(48,'#713553'),(99,'#df5054'),(162,'#ff9948'),
             (209,'#fff093'),(288,'#fd5d24')]
    for (a,c),(b,end) in zip(stops,stops[1:]):
        for y in range(a,b):
            line(img,pg.Color(c).lerp(pg.Color(end),(y-a)/(b-a)),(0,y),(512,y))
    for r,c in [(56,'#e76553'),(46,'#ff8952'),(39,'#ffbc5f'),(33,'#fff59c')]:
        circle(img,c,(117,109),r)
    for i in range(75):
        y = rng.randrange(65,150)
        rect(img,'#ff8b59' if y>110 else '#ec6457',(rng.randrange(512),y,rng.randint(9,65),rng.randint(1,3)))
    for i in range(76):
        x,y = rng.randrange(512),rng.randint(-10,36)
        for j in range(4):
            ellipse(img,'#46264d' if y<16 else '#693050',
                    (x+j*12,y-rng.randint(7,22),rng.randint(30,75),rng.randint(12,24)))
    return img


@lru_cache(maxsize=2)
def ridge(near):
    img=pg.Surface((1024,288),pg.SRCALPHA)
    rng=Random(81+near)
    for x in range(-48,1130,48):
        h=rng.randint(20,83)
        base=252 if near else 196
        top=base-h
        a,b,c=('#562647','#86314b','#b94243') if near else ('#b54554','#d45b54','#ff8259')
        polygon(img,a,[(x-90,base),(x-22,top+22),(x,top),(x+18,top+26),(x+88,base)])
        polygon(img,b,[(x-84,base),(x,top),(x-9,top+31),(x+8,base)])
        polygon(img,c,[(x-77,base),(x,top),(x-17,top+27)])
        if near:
            for j in range(7):
                u=x+rng.randint(-38,38)
                y=rng.randint(202,244)
                polygon(img,'#462443',[(u-12,252),(u,y),(u+6,y-4),(u+9,252)])
    return img


@lru_cache(maxsize=1)
def cone():
    img=pg.Surface((444,254),pg.SRCALPHA)
    rng=Random(29)
    # Wind shears a column of ash into uneven, overlapping clouds.
    clouds = [(219,68,11),(229,56,13),(219,49,12),(232,42,18),(249,37,17),
              (269,32,14),(268,20,23),(247,15,28),(221,16,24),(289,6,25),
              (315,18,16),(336,9,13),(358,4,10)]
    for color,oy,shrink in [('#c75350',6,0),('#8e354b',2,1),('#512347',-2,1),('#382042',-7,4)]:
        for x,y,r in clouds:
            circle(img,color,(x,y+oy),r-shrink)
    for i in range(30):
        u,v=rng.randint(204,342),rng.randint(2,56)
        rect(img,'#803350',(u,v,rng.randint(3,14),1))
    for j in range(28):
        x=222+rng.randint(-22,22)
        polygon(img,rng.choice(('#ff5235','#ff8336','#ffd454')),[(222,100),(x,87-rng.randrange(24)),(x+6,99)])
    polygon(img,'#5e2947',[(0,228),(101,170),(170,117),(195,85),(249,85),(281,126),(350,176),(444,219),(444,253),(0,253)])
    for d in (-1,1):
        for j in range(12):
            u=222+d*rng.randint(2,25)
            end=222+d*(j*15+13)
            polygon(img,rng.choice(('#80324b','#983c4f','#522648','#732b45')),
                    [(u,89),(end,228),(end+d*28,239)])
        for j in range(4):
            x,y=222+d*(4+j*6),87
            points=[(x,y)]
            for k in range(8):
                x+=d*(j*3+k+rng.randint(-4,6))
                y+=rng.randint(8,17)
                points.append((x,y))
            lines(img,'#c73b3f',False,points,7)
            lines(img,'#ff6134',False,points,3)
            lines(img,'#ffb541',False,points[:5],1)
    ellipse(img,LAVA,(194,82,57,9))
    ellipse(img,HOT,(198,83,49,5))
    # Haze separates the eruption from enemies on the nearer islands.
    img.fill((255,255,255,202),special_flags=pg.BLEND_RGBA_MULT)
    return img


def sky(img,cx,cy,t):
    img.blit(horizon(),(0,0))
    for near in (False,True):
        offset = -round(cx*(.15 if near else .046))%1024
        for u in (offset-1024,offset):
            img.blit(ridge(near),(u,0))
        if not near:
            # The distant vent stays in view while the foothills stream past.
            x=320+round(64*sin(cx*.0008))
            img.blit(cone(),(x-222,0))
            for i in range(43):
                f=(t*(.55+i%5*.05)+i*.302)%1
                u=x+round((i%13-6)*11*f)
                y=85+round(54*f*f-4*f*(1-f)*(19+i%6*7))
                rect(img,HOT if i%3 else LAVA,(u,y,2,2))
    rect(img,'#ff5a22',(0,250,512,38))
    for i in range(120):
        x=int(i*97+sin(t+i)*6-cx*.19)%544-32
        y=250+i*17%38
        rect(img,('#ff8320','#c63638','#ffe66b','#842743')[i%4],(x,y,7+i%29,1+i%3))


def embers(img,g):
    for i in range(68):
        v=1+i%3
        x=(i*167-g.camera_x*.17*v+9*sin(i+g.time)+g.time*13)%515
        y=(i*83-g.time*15*v)%291
        rect(img,(GOLD,'#ff6e37','#ffe18e')[i%3],(int(x),int(y),1+(i%7==0),v))


@lru_cache(maxsize=24)
def island(tile):
    w=tile.right-tile.left
    img=pg.Surface((w+144,310),pg.SRCALPHA)
    x,y=72,132
    rng=Random(tile.seed)
    if not tile.site:
        for i in range(5):
            u=x+12+i*7
            h=rng.randint(9,34)
            polygon(img,INK,[(u-8,y),(u-4,y-h),(u+4,y-h+5),(u+9,y)])
            polygon(img,'#82374c',[(u-3,y-h+2),(u+4,y-h+5),(u+7,y)])
    for i in range(0,w,16):
        d=tile.depth(tile.left+i)
        u=x+i
        rect(img,INK,(u,y,16,d))
        for k in range(0,d,16):
            v=y+k
            c=rng.choice(('#422341','#3a223c','#512442','#352035'))
            polygon(img,c,[(u+1,v+2),(u+14,v),(u+15,v+13),(u+6,v+16),(u+1,v+12)])
            polygon(img,'#6a324a',[(u+2,v+2),(u+14,v),(u+9,v+4),(u+2,v+9)])
        if rng.random()<.28:
            polygon(img,INK,[(u,y+d-1),(u+9,y+d+17),(u+15,y+d-1)])
            circle(img,LAVA,(u+9,y+d+14),2)
    for i in range(0,w,4):
        h=rng.randint(6,12)
        rect(img,'#b42d38',(x+i,y,4,h+3))
        rect(img,LAVA,(x+i,y,4,h))
        rect(img,GOLD,(x+i,y,4,h//2))
    rect(img,INK,(x,y-2,w,5))
    rect(img,'#ffe792',(x,y-2,w,2))
    return img


@lru_cache(maxsize=1)
def foreground():
    img=pg.Surface((1080,288),pg.SRCALPHA)
    rng=Random(13)
    polygon(img,INK,[(0,288),(106,99),(160,80),(204,0),(865,0),(967,147),(1080,288)])
    for i in range(20):
        x=180+i*36
        polygon(img,rng.choice(('#391d36','#46233c','#59253d')),
                [(x,0),(x+26,0),(x+60,177),(x+18,288),(x-35,288),(x+6,161)])
        if i%4==0:
            pts=[(x,0),(x-12,56),(x+40,121),(x+29,185),(x-50,288)]
            lines(img,'#8a2938',False,pts,18)
            lines(img,LAVA,False,pts,6)
            lines(img,GOLD,False,pts,2)
    return img


def flame(img,x,y,h,frame):
    for j,c in enumerate(('#c72636','#ff4c14','#ffb416','#fffda0')):
        w=max(2,int(h*(.5-j*.105)))
        r=int(h*(1-j*.21))
        f=round(w*sin(frame*pi/2+j)*.58)
        polygon(img,c,[(x-w,y),(x-w+1,y-r*2//3),(x-w//2,y-r//2),
                       (x+f,y-r),(x+w//2,y-r//3),(x+w,y-2*r//3),(x+w,y),(x,y+w//3)])


@lru_cache(maxsize=48)
def skeleton(facing,pose,frame):
    img=pg.Surface((108,58),pg.SRCALPHA)
    bone,ivory='#e6ac88','#fff4cf'
    # Both feet finish 17 pixels below the center of the sprite.
    for d in (-1,1):
        x=54+d*5
        v=45-(3 if frame==1+d else 0)
        line(img,INK,(54,33),(x,v),6)
        line(img,bone,(54,33),(x,v),3)
        rect(img,INK,(x-3,v-3,10,5))
        rect(img,ivory,(x-1,v-2,7,2))
    rect(img,INK,(45,21,18,16),border_radius=4)
    for v in (25,29,33):
        line(img,bone,(48,v),(60,v),2)
    line(img,ivory,(54,23),(54,34),2)
    flame(img,54,18,18,frame)
    rect(img,INK,(44,11,22,15),border_radius=6)
    rect(img,ivory,(46,12,18,11),border_radius=4)
    rect(img,bone,(51,20,11,6))
    for x in (49,58):
        rect(img,INK,(x,16,6,5))
        rect(img,LAVA,(x+2,18,3,2))
    for x in (53,57,60):
        rect(img,INK,(x,23,1,3))
    hand=(65,29)
    tip={'windup':(58,3),'cut':(101,30),'recover':(85,39)}.get(pose,(86,12))
    for c,w in ((INK,8),(LAVA,5),(HOT,2)):
        line(img,c,hand,tip,w)
    if pose=='cut':
        polygon(img,'#ff9825',[(82,7),(103,26),(98,40),(97,27)])
    if pose=='windup':
        flame(img,69,16,14,frame)
    circle(img,INK,hand,5)
    circle(img,bone,hand,3)
    return img if facing>0 else pg.transform.flip(img,True,False)


@lru_cache(maxsize=16)
def sprite(facing,charging,frame):
    img=pg.Surface((44,46),pg.SRCALPHA)
    if charging:
        circle(img,'#fff18b',(22,23),19,2)
    flame(img,22,31,30 if charging else 26,frame)
    for d in (-1,1):
        flame(img,22+d*14,28,10,(frame+d)%4)
    polygon(img,INK,[(11,23),(15,17),(22,21),(29,17),(33,23),(29,32),(22,36),(15,32)])
    for x in (15,24):
        line(img,HOT,(x,23),(x+5,25),3)
    polygon(img,GOLD,[(20,29),(25,29),(22,33)])
    return img if facing>0 else pg.transform.flip(img,True,False)


def fireball(img,s,dx,dy):
    x,y=round(s.x)+dx,round(s.y)+dy
    for i,c in enumerate((INK,LAVA,GOLD,HOT)):
        circle(img,c,(x,y),7-i*2)
    for i in range(1,4):
        circle(img,LAVA,(int(x-s.vx*.028*i),int(y-s.vy*.028*i)),4-i)


def golem(screen, b, dx, dy, t):
    """Articulated basalt plates over a molten core. All poses share a foot anchor."""
    x,y = round(b.x)+dx, b.y+dy
    frame = int(t*9)%4
    f = b.progress
    if not b.hp:
        # The core shatters, leaving nothing on the travel path.
        age = b.dead_time
        for i in range(43):
            u = x + round(sin(i*3.7)*(12+age*(50+i%8*15)))
            v = y - 51 + round(198*age**2-age*(40+i%11*15)+17*cos(i))
            r = int((1.12-age)*(2+i%6))
            if r>0 and v<y:
                c = (GOLD,LAVA,INK,'#844259')[i%4]
                polygon(screen,c,[(u-r,v-r),(u+r,v-r//2),(u+r//2,v+r),(u-r,v+r//2)])
        return

    ellipse(screen,INK,(x-43,y-2,86,5))

    # Height above the island is local negative Y. Raise both gauntlets
    # before the impact, then settle the shoulders and hands independently.
    lift = f*f if b.phase=='lift' else (1-f*f if b.phase=='swing' else 0)
    crouch = 1 if b.phase=='impact' else (max(0,1-3*f) if b.phase=='rest' else 0)
    wake = (1-f)**2 if b.phase=='wake' else 0
    stride=sin(b.stride) if b.phase=='walk' else 0
    bob=round(1.7*sin(t*4)+13*crouch-5*lift+26*wake+abs(stride)*2)
    img=pg.Surface((168,132),pg.SRCALPHA)
    def p(a,z):
        return round(84+a),round(130+z)
    def poly(c,*pts):
        polygon(img,c,[p(*pt) for pt in pts])
    def rock(a,z,w,h,light='#886073',mid='#543f59'):
        # Chamfered boulders with an upper sunlit bevel and a dark underside.
        pts=[(a-w*.46,z-h),(a+w*.53,z-h),(a+w,z-h*.47),(a+w*.88,z+h*.56),
             (a+w*.47,z+h),(a-w*.7,z+h*.86),(a-w,z+h*.28),(a-w*.88,z-h*.53)]
        poly(mid,*pts)
        poly(light,pts[7],pts[0],pts[1],(a+w*.26,z-h*.55),(a-w*.49,z-h*.45))
        poly('#36253f',pts[2],pts[3],pts[4],pts[5],(a-w*.38,z+h*.29),(a+w*.54,z+h*.22))
        poly('#241b35',pts[3],pts[4],pts[5],(a+w*.34,z+h*.5))
        lines(img,'#180f26',True,[p(*pt) for pt in pts],2)
    def gem(a,z,w,h,c):
        poly(c,(a-w,z),(a,z-h),(a+w,z),(a,z+h))
    heat=HOT if b.hot else GOLD
    for d in (-1,1):
        foot = -9-abs(stride)*6 if d*stride>0 else -9
        u = 18*d+stride*d*5
        rock(u,-23,10,14)
        line(img,LAVA,p(u-6,-18),p(u+6,-18),4)
        rock(u+2,foot,15,9)
        rock(u+10,foot+3,7,5)
    rock(0,-29+bob*.35,22,12)
    poly(LAVA,(-26,-55+bob),(26,-55+bob),(14,-25+bob*.4),(0,-18+bob*.4),(-16,-25+bob*.4))
    rock(0,-49+bob,32,24)
    for d in (-1,1):
        for i in range(2):
            a=d*(24+13*i)
            z=-63+bob+4*i
            poly(INK,(a-11,z),(a+d*10,z-25+i*4),(a+11,z))
            poly('#bd6b56',(a-5,z),(a+d*9,z-22+i*4),(a+3,z-3))
        rock(26*d,-54+bob,16,15)
        poly(LAVA,(5*d,-57+bob),(31*d,-59+bob),(24*d,-51+bob),(10*d,-46+bob))
        poly(GOLD,(8*d,-54+bob),(26*d,-57+bob),(21*d,-54+bob))
        a=43*d+7*d*lift+stride*d*4
        z=-27+13*crouch-64*lift+9*wake+stride*d*5
        line(img,INK,p(30*d,-51+bob),p(a,z),21)
        line(img,LAVA,p(30*d,-51+bob),p(a,z),13)
        line(img,heat,p(30*d,-51+bob),p(a,z),5)
        rock(34*d,-50+bob,14,12)
        rock(a,z,19,17,'#9b6161')
        poly('#ff5b1d',(a-14,z-2),(a+15,z-5),(a+13,z+2),(a-12,z+4))
        for k in (-1,0,1):
            rock(a+10*k,z+7,6,7,'#ad7666')
        gem(a,z-7,5,6,INK)
        gem(a,z-7,3,4,heat)
    # A bright furnace window and an angular, recessed face.
    cx,cy=4,-47+bob
    gem(cx,cy,17,19,INK)
    gem(cx,cy,13,16,LAVA)
    gem(cx,cy,10,13,heat)
    gem(cx,cy,5+round(sin(t*8)),9,'#fffada')
    gem(cx,cy,3,5,'#ff7327')
    hx,hz=6,-75+bob
    flame(img,*p(hx,hz-6),24 if b.hot else 17,frame)
    rock(hx,hz,17,14,'#a37872')
    poly(INK,(hx-14,hz-4),(hx+15,hz-3),(hx+12,hz+9),(hx-9,hz+9))
    for d in (-1,1):
        poly(heat,(hx+2,hz+1),(hx+3+10*d,hz-2),(hx+2+8*d,hz+3),(hx+3,hz+4))
    line(img,LAVA,p(hx-4,hz+7),p(hx+8,hz+7),2)
    for i in range(8):
        v=(t*27+i*13)%34
        u=round(sin(i*6.8+t*2)*(14+v*.45))
        rect(img,heat,(*p(hx+u,hz-13-v),2,2))
    if b.facing<0:
        img=pg.transform.flip(img,True,False)
    if t-b.hit<.055:
        img.fill((126,88,52,0),special_flags=pg.BLEND_RGB_ADD)
    screen.blit(img,(x-84,y-130))

    # Keep warning marks visible in front of the golem and under the player.
    for pos,speed in b.waves:
        u=round(pos)+dx
        d=1 if speed>0 else -1
        for i in reversed(range(4)):
            flame(screen,u-d*i*7,y-3,23-i*4,(frame+i)%4)
    for pos in b.vents:
        u=round(pos)+dx
        if b.phase == 'mark':
            color=HOT if int(t*6)%2 else GOLD
            rect(screen,INK,(u-16,y-5,33,6))
            rect(screen,color,(u-15,y-4,31,3))
            for n in range(2):
                v=y-32-n*7-round(5*f)
                arrow=[(u-6,v),(u,v-5),(u+6,v)]
                lines(screen,INK,False,arrow,4)
                lines(screen,color,False,arrow,2)
        elif b.phase == 'erupt':
            h=round(80+sin(t*26+u)*5)
            for w,c in ((16,'#ba2335'),(13,LAVA),(8,GOLD),(4,HOT)):
                polygon(screen,c,[(u-w,y),(u-w+3,y-h+16),(u-3,y-h+24),
                                  (u+2,y-h),(u+w,y-h+18),(u+w,y)])
            for j in range(5):
                circle(screen,GOLD,(u+round(13*sin(j*9)),y-h-((j*7+frame*2)%18)),2)
    if b.phase in ('lift','swing'):
        span=round(68*(f if b.phase=='lift' else 1))
        line(screen,HOT,(x-span,y-3),(x+span,y-3),2)
