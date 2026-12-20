"""Segmented pixel armor, articulated hammer and impact effects for Vargos."""
from math import sin, cos, pi
import pygame as pg
from adventure import GROUND
from pygame.draw import polygon, line, circle, rect, ellipse

INK = '#100f24'
DEEP = '#27243e'
SHADE = '#3a3b5f'
STEEL = '#697694'
LIT = '#aabbd2'
RIM = '#e5f4f4'
BRASS = '#b35826'
GOLD = '#f3a132'
GLINT = '#ffe889'
RED = '#ca2639'


def draw_knight(screen, b, t):
    # Draw facing right. Foot position is the origin of the rig.
    s = pg.Surface((280,200),pg.SRCALPHA)
    root = 136
    def point(x,y):
        return round(root+x),round(186+y)
    def poly(c,*pairs):
        polygon(s,c,[point(*p) for p in pairs])
    def stroke(c,a,z,w=1):
        line(s,c,point(*a),point(*z),w)
    def disk(c,x,y,r):
        circle(s,c,point(x,y),r)
    def block(c,x,y,w,h,r=0):
        rect(s,c,(*point(x,y),w,h),border_radius=r)
    def rivet(x,y):
        disk(INK,x,y,3)
        disk(GOLD,x,y,2)
        disk(GLINT,x,y-1,1)
    def armor(x,y,w,h):
        block(INK,x,y,w,h,4)
        block(SHADE,x+2,y+2,w-4,h-4,3)
        block(STEEL,x+3,y+2,w-7,h-8,3)
        block(LIT,x+4,y+2,w-9,3,1)
        block(RIM,x+6,y+2,5,1)
        block(BRASS,x+2,y+h-5,w-4,3,1)
        block(GOLD,x+3,y+h-5,w-7,1)

    walk = b.phase == 'stalk'
    stride = sin(b.stride) if walk else 0
    lift = b.duck + sin(t*3)*.95
    x = b.lean*b.facing
    y = -56 + lift
    fire = b.hp <= b.max_hp//2
    ember = '#ff7433' if fire else '#68f8fa'
    # Cloth folds trail the shoulders and lift as the knight steps.
    for i,c in enumerate(('#441431','#832039','#b7283f','#e1383a')):
        k = -59+8*i + 4*sin(t*4+i) - 5*abs(stride)
        poly(INK,(x-10,y-20),(k-3,-8-i*4),(k+12,-13),(x+18,y-12))
        poly(c,(x-14,y-19),(k,-11-i*4),(k+12,-16),(x+18,y-10))
    for side in (-1,1):
        u=side*(15+stride*7)
        v=-max(0,side*cos(b.stride))*7 if walk else 0
        stroke(INK,(0,y+23),(u,v-12),18)
        armor(u-10,v-26,20,20)
        armor(u-9,v-12,27,12)
        armor(u-10,v-31,22,13)
        rivet(u+2,v-25)
    # Layered faulds, belt and breastplate.
    block(INK,x-22,y+9,43,23,6)
    for i in range(3):
        armor(x-21-i,y+12+i*6,42+2*i,12)
    poly(INK,(x-10,y+13),(x+9,y+13),(x+11,y+42),(x,y+49),(x-10,y+42))
    poly(RED,(x-7,y+16),(x+6,y+16),(x+8,y+40),(x,y+46),(x-7,y+40))
    stroke(GOLD,(x,y+23),(x,y+42),2)
    armor(x-20,y+8,40,13)
    rivet(x+3,y+14)
    block(INK,x-25,y-22,50,37,8)
    poly(STEEL,(x-23,y-13),(x-11,y-22),(x+20,y-19),(x+22,y-4),(x+5,y+10),(x-17,y+5))
    poly(SHADE,(x-20,y-12),(x+5,y-4),(x+5,y+10),(x-19,y+6))
    poly(LIT,(x+6,y-5),(x+21,y-14),(x+20,y-7),(x+6,y+4))
    stroke(GOLD,(x-17,y-13),(x+5,y-5),3)
    stroke(GLINT,(x+5,y-5),(x+21,y-14),2)
    disk(INK,x+5,y-4,6)
    disk(ember,x+5,y-4,4)
    disk(RIM,x+6,y-5,2)
    # Helmet with a high crest, recessed visor and fluted face guard.
    hx,hy=x+3,y-35
    for i,c in enumerate((INK,'#841932',RED,'#ff5539')):
        points=[(hx,hy-8),(hx-8,hy-26+i),(hx-22,hy-27+i),
                (hx-36,hy-19+i),(hx-46,hy-15+4*sin(t*5)+i)]
        pg.draw.lines(s,c,False,[point(*p) for p in points],12-i*3)
    armor(hx-7,hy-20,13,12)
    block(INK,hx-17,hy-14,35,34,10)
    block(STEEL,hx-15,hy-12,31,29,9)
    block(LIT,hx-10,hy-11,23,9,6)
    block(RIM,hx-5,hy-10,11,2)
    poly(SHADE,(hx-15,hy-5),(hx-5,hy-10),(hx-5,hy+15),(hx-14,hy+12))
    poly(INK,(hx-9,hy-2),(hx+21,hy-4),(hx+18,hy+14),(hx+9,hy+21),(hx-7,hy+15))
    stroke(ember,(hx-5,hy+1),(hx+5,hy+4),3)
    stroke(ember,(hx+10,hy+4),(hx+16,hy),3)
    poly(STEEL,(hx-5,hy+6),(hx+7,hy+9),(hx+17,hy+5),(hx+16,hy+13),(hx+8,hy+18),(hx-5,hy+13))
    for i in range(4):
        stroke(DEEP,(hx-2+i*5,hy+9),(hx-2+i*5,hy+13),2)
    stroke(GOLD,(hx+6,hy-13),(hx+8,hy+10),3)
    stroke(GLINT,(hx+7,hy-12),(hx+8,hy),1)
    rivet(hx-10,hy+5)
    # Grip positions move with the haft. Both elbows follow their own grip.
    a=b.angle
    def grip(u,v=0):
        return (x+9+u*cos(a)-v*sin(a), -56+b.duck+u*sin(a)+v*cos(a))
    for i in (1,-1):
        sx,sy=x+i*20,y-9
        gx,gy=grip(22 if i==1 else 0)
        ex,ey=(sx+gx)*.5+(9 if i==1 else -6),(sy+gy)*.5+17
        for c,w in ((INK,17),(SHADE,13),(STEEL,8)):
            stroke(c,(sx,sy),(ex,ey),w)
            stroke(c,(ex,ey),(gx,gy),w)
        armor(ex-8,ey-8,17,14)
        armor(sx-15,sy-13,30,22)
        for k in (-8,0,8):
            rivet(sx+k,sy+2)
    for c,w in ((INK,10),(BRASS,6),(GLINT,2)):
        stroke(c,grip(-19),grip(73),w)
    for u in (-19,38,52):
        stroke(INK,grip(u,-6),grip(u,6),5)
        stroke(GOLD,grip(u,-5),grip(u,5),3)
    for u in (0,22):
        gx,gy=grip(u)
        armor(gx-8,gy-8,17,16)
        for k in (-3,1,5):
            stroke(DEEP,(gx+k,gy-5),(gx+k,gy+3))
    # Oversized beveled steel sledge with metal end caps and a glowing rune.
    def face(c,u,v,w,h):
        poly(c,grip(u,v),grip(u+w,v),grip(u+w,v+h),grip(u,v+h))
    face(INK,59,-26,38,52)
    face(SHADE,61,-24,34,48)
    face(STEEL,64,-23,27,42)
    face(LIT,65,-21,5,39)
    for v in (-26,15):
        face(INK,55,v,46,12)
        face(STEEL,57,v+2,42,8)
        face(LIT,58,v+2,38,3)
        face(RIM,60,v+2,13,1)
        face(GOLD,59,v+8,38,2)
    for r,c in ((15,INK),(12,GOLD),(10,DEEP),(6,ember),(3,RIM)):
        poly(c,grip(78-r,0),grip(78,-r),grip(78+r,0),grip(78,r))
    if b.facing<0:
        s=pg.transform.flip(s,True,False)
        root=279-root
    if t-b.hit<.05:
        s.fill((115,85,55,0),special_flags=pg.BLEND_RGB_ADD)
    if not b.hp:
        s.fill((255,255,255,max(0,255-int(b.dead_time*270))),special_flags=pg.BLEND_RGBA_MULT)
    screen.blit(s,(round(b.x)-root,round(b.y)-186))
    if b.impact>0:
        f=1-b.impact/.28
        px,py=b.hammer
        for i in range(19):
            u,v=cos(i*2.4),abs(sin(i*2.4))
            r=f*(27+i*3)
            ex,ey=px+r*u,GROUND-2-r*v+32*f*f
            if ey<GROUND:
                line(screen,GLINT if i%2 else ember,(ex,ey),(ex-6*u,ey+6*v),2)
