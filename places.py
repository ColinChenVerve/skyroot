"""Artwork and controls for the Lantern Inn and the Sunken Temple."""
from functools import lru_cache
from math import sin, cos, pi
from random import Random
import pygame as pg
from pygame.draw import rect, line, circle, polygon, ellipse
from interface import label, panel, key, GOLD, WHITE, DARK
from adventure import SHOPS, DIALOGUE, STATIONS, ARENA_WIDTH, ARENA_HEIGHT, GROUND
from frost import SUMMIT
from keep import bridge_number
from cinder import FORGE, VOLCANO
from menus import draw_reward
from knight import draw_knight
import winter
from art import vine

INK = '#291d33'
WOOD = '#7f4140'
TRIM = '#c17143'


def timber(img, x, y, w, h):
    rect(img, INK, (x,y,w,h))
    rect(img, WOOD, (x+1,y+1,w-2,h-2))
    if w >= h:
        line(img, TRIM, (x+1,y+1), (x+w-2,y+1))
        line(img, '#542c38', (x+3,y+h-3), (x+w-3,y+h-3))
    else:
        line(img, TRIM, (x+1,y+1), (x+1,y+h-2))
        line(img, '#542c38', (x+w-3,y+3), (x+w-3,y+h-3))


def lamp(img, x, y, t):
    for r,a in [(26,17),(17,26),(10,46)]:
        halo = pg.Surface((r*2,r*2),pg.SRCALPHA)
        circle(halo,(255,169,42,a),(r,r),r)
        img.blit(halo,(x-r,y-r))
    rect(img, INK, (x-5,y-7,11,15),border_radius=3)
    rect(img, '#f78726', (x-4,y-5,9,10),border_radius=2)
    rect(img, '#fff399', (x-2,y-3,5,7+int(1.3*sin(t*7+x))))


def window(img, x, y, w, h, night=False):
    rect(img, INK, (x,y,w,h),border_radius=6)
    rect(img, '#4b719d' if night else '#f58c31',(x+3,y+3,w-6,h-6),border_radius=4)
    rect(img, '#80b3c2' if night else '#ffde6e',(x+3,y+9,w-6,h-12))
    if night:
        circle(img, '#ffffbb', (x+11,y+10), 4)
        for k in range(4):
            px = x + 7 + 7*k
            polygon(img, '#244668', [(px-5,y+h-3),(px,y+h-18-k%3*5),(px+5,y+h-3)])
    line(img, INK, (x+w//2,y), (x+w//2,y+h), 3)
    line(img, INK, (x,y+h//2), (x+w,y+h//2), 3)
    timber(img,x-3,y+h-2,w+6,5)


def door(img, x, y):
    rect(img,INK,(x-18,y-53,36,53),border_top_left_radius=16,border_top_right_radius=16)
    rect(img,'#67353a',(x-14,y-49,28,49),border_top_left_radius=13,border_top_right_radius=13)
    for k in (-9,-3,3,9):
        line(img, '#9d4e38', (x+k,y-41),(x+k,y-1),2)
    circle(img, INK,(x,y-35),9)
    circle(img, GOLD,(x,y-35),6)
    line(img, INK,(x-6,y-35),(x+6,y-35),2)
    line(img, INK,(x,y-41),(x,y-30),2)
    circle(img,GOLD,(x+9,y-16),2)


@lru_cache(maxsize=1)
def inn():
    img = pg.Surface((280,155),pg.SRCALPHA)
    rng=Random(43)
    rect(img,INK,(17,53,246,102))
    rect(img,'#ecb76a',(21,60,238,95))
    for x in (20,77,105,168,196,251):
        timber(img,x,63,9,92)
    for x in (44,87,185,225):
        window(img,x-13,108,26,32)
    for y in (70,92,149):
        timber(img,17,y,246,7)
    rect(img,INK,(207,12,24,51))
    for y in range(14,55,7):
        rect(img,'#90534c',(209,y,20,6))
    timber(img,204,10,30,7)
    # Layered roof tiles and central gable
    for i in range(8):
        x=42-i*5
        y=23+i*7
        rect(img,INK,(x,y,280-2*x,12))
        for u in range(x+2,277-x,11):
            rect(img,rng.choice(['#ac3436','#c44731','#963142']),(u,y+1,10,8))
            rect(img,'#e57742',(u,y+1,9,2))
    polygon(img,INK,[(80,69),(140,0),(200,69)])
    polygon(img,'#f1bd72',[(89,69),(140,10),(191,69)])
    for d in (-1,1):
        for i in range(15):
            rect(img,'#79263a',(136+d*i*4,2+i*4,10,8))
            rect(img,'#de5234',(136+d*i*4,2+i*4,10,3))
        line(img,WOOD,(140,14),(140+d*42,65),5)
    circle(img,INK,(140,45),17)
    circle(img,'#ffb631',(140,45),13)
    circle(img,'#fff797',(140,45),9)
    for i in range(4):
        a=i*pi/2
        line(img,WOOD,(140,45),(140+int(cos(a)*14),45+int(sin(a)*14)),3)
    timber(img,88,68,104,23)
    label(img,'LANTERN INN',140,76,GOLD,center=True)
    door(img,140,155)
    for x in (20,28,74,201,246,256):
        vine(img,x,82,rng.randint(12,40),rng)
    return img


def portal(img,x,y,t,cleared,summit=False):
    for side in (-1,1):
        for i in range(9):
            u=x+side*51
            rect(img,INK,(u-8,y-i*10-10,17,11))
            rect(img,'#51617c',(u-6,y-i*10-9,13,8))
            rect(img,'#849299',(u-6,y-i*10-9,13,2))
            if i%2:
                rect(img,'#75ffe7',(u-1,y-i*10-7,3,4))
    for r in range(47,0,-1):
        c=pg.Color('#42fbd7' if not cleared else '#ffda5a').lerp(pg.Color('#271946'), min(1,(47-r)/12))
        ellipse(img,c,(x-r,y-54-int(1.21*r),2*r,round(2.42*r)))
    for i in range(30):
        a=t*1.6+i*2.4
        r=(i*17-t*16)%38
        circle(img,'#ffdb7b' if cleared else '#48dafa',(int(x+cos(a)*r),int(y-54+sin(a)*r*1.2)),1+i%2)
    for i in range(13):
        a=i*pi/12
        u,v=int(x+51*cos(a)),int(y-58-58*sin(a))
        circle(img,INK,(u,v),10)
        circle(img,'#4e5476',(u,v),8)
        circle(img,'#817da0',(u,v-3),5)
        circle(img,'#4affdb',(u,v),2)
    timber(img,x-59,y-6,118,7)
    label(img,'CLEARED' if cleared else ('DRAGON' if summit else 'TEMPLE'),x,y-57,WHITE,center=True)


def villager(screen,px,py,smith):
    img = pg.Surface((32,40),pg.SRCALPHA)
    x,y=16,40
    cloak = '#963339' if smith else '#31887d'
    fur = '#ad6137' if smith else '#d79a5c'
    for d in (-1,1):
        circle(img,INK,(x+d*9,y-33),6)
        circle(img,fur,(x+d*9,y-33),4)
        rect(img,INK,(x+d*6-3,y-6,7,6))
    rect(img,INK,(x-11,y-22,22,19),border_radius=4)
    rect(img,cloak,(x-9,y-20,18,15),border_radius=3)
    rect(img,'#523044' if smith else '#ffe5ae',(x-5,y-16,10,11))
    rect(img,INK,(x-13,y-36,26,20),border_radius=8)
    rect(img,fur,(x-11,y-34,22,16),border_radius=7)
    for d in (-1,1):
        circle(img,'#ffe7b0',(x+d*5,y-26),5)
        rect(img,INK,(x+d*5-1,y-29,3,5))
        circle(img,fur,(x+d*10,y-12),3)
    polygon(img,INK,[(x-3,y-24),(x+3,y-24),(x,y-21)])
    if smith:
        rect(img,INK,(x-14,y-34,28,5))
        for d in (-1,1):
            circle(img,'#f09c37',(x+d*6,y-32),5)
            circle(img,'#4c6780',(x+d*6,y-32),3)
    else:
        circle(img,'#ec4f46',(x+9,y-34),4)
        circle(img,GOLD,(x+9,y-34),2)
    screen.blit(pg.transform.scale(img,(20,25)), (px-10,py-25))


@lru_cache(maxsize=1)
def interior():
    img=pg.Surface((512,288))
    img.fill('#2e1a31')
    rng=Random(4)
    for x in range(12,503,15):
        rect(img,rng.choice(['#582c34','#663337','#4a2834']),(x,16,14,215))
    for x in (12,82,209,324,491):
        timber(img,x,12,10,224)
        for d in (-1,1):
            line(img,INK,(x+5,116),(x+5+d*49,63),11)
            line(img,WOOD,(x+5,116),(x+5+d*49,63),7)
    for y in (6,60,223,231,256,275):
        timber(img,0,y,512,12)
    for x in (100,433):
        window(img,x,95,34,53,True)
    door(img,49,231)
    for y in (115,140,165):
        timber(img,146,y,56,6)
        for x in range(150,198,9):
            c=rng.choice(['#6bb183','#ab5264','#cc8643'])
            rect(img,c,(x,y-9,6,9),border_radius=2)
            rect(img,c,(x+2,y-13,2,6))
            rect(img,'#fffac0',(x+1,y-6,4,3))
    timber(img,95,177,111,46)
    for x in range(97,203,14):
        timber(img,x,180,13,42)
    timber(img,92,174,117,8)
    timber(img,225,109,84,67)
    rect(img,'#502532',(229,113,76,59))
    for i in range(6):
        x,y=233+(i%3)*23,117+(i//3)*26
        rect(img,'#ffdc90',(x,y,18,22))
        for v in range(5,19,4):
            line(img,WOOD,(x+3,y+v),(x+13-i%3,y+v))
        circle(img,'#ac3232',(x+10,y+2),2)
    for x in (347,374,401):
        line(img,INK,(x,100),(x,151),7)
        line(img,'#b2d8de',(x,101),(x,139),4)
        line(img,GOLD,(x-8,139),(x+8,139),3)
    for y in range(5):
        for i in range(4):
            rect(img,'#574453',(340+i*17,157+y*14,16,13))
    rect(img,INK,(349,170,49,60),border_radius=14)
    for x in (112,155,201,302,444):
        line(img,INK,(x,66),(x,85),2)
    for x,txt in STATIONS.items():
        label(img,txt,x,190 if txt=='QUEST BOARD' else 166,GOLD,center=True)
    return img


@lru_cache(maxsize=1)
def temple():
    img=pg.Surface((ARENA_WIDTH,ARENA_HEIGHT))
    rng=Random(72)
    img.fill('#132137')
    for y in range(0,GROUND,15):
        for x in range(-18*(y//15%2),ARENA_WIDTH,36):
            rect(img,rng.choice(['#1b3646','#193444','#1e394a']),(x,y,35,14))
    for x in (86,242,398,554):
        rect(img,'#0e1c37',(x-56,60,112,238),border_top_left_radius=56,border_top_right_radius=56)
        rect(img,'#236073',(x-46,70,92,211),border_top_left_radius=46,border_top_right_radius=46)
        for k in range(16):
            u=x+rng.randint(-38,38)
            rect(img,'#338693',(u,119,rng.randint(1,4),160))
        for i in range(13):
            a=pi*i/12
            circle(img,'#37616a',(round(x+51*cos(a)),round(119-52*sin(a))),7)
        circle(img,'#86dac0',(x,131),17)
        polygon(img,'#137578',[(x,112),(x+11,131),(x,150),(x-11,131)])
        for k in range(13):
            circle(img,'#133b4b',(x+rng.randrange(-50,50),269),rng.randrange(10,31))
    for x in (2,164,320,476,638):
        for y in range(54,GROUND+1,18):
            rect(img,'#122438',(x-14,y,28,18))
            rect(img,'#284251',(x-12,y+1,24,16))
            rect(img,'#38636a',(x-10,y+2,5,14))
        for y in (54,263,274):
            rect(img,'#16263e',(x-19,y,38,12))
            rect(img,'#507579',(x-17,y+2,34,4))
    for y in (44,GROUND,GROUND+21):
        for x in range(0,ARENA_WIDTH,32):
            rect(img,'#152339',(x,y,32,21))
            rect(img,'#394358',(x+1,y+1,30,18))
            rect(img,'#7a8494',(x,y,32,3))
    for i in range(42):
        vine(img,rng.randrange(ARENA_WIDTH),59,rng.randint(6,59),rng)
    for x in range(0,ARENA_WIDTH,3):
        rect(img,'#248a83',(x,GROUND,3,rng.randrange(1,7)))
    return img


def draw_location(img,g):
    t=g.time
    if g.room == 'summit':
        img.blit(winter.lair(),(0,0))
        winter.dragon(img,g.boss,t)
    elif g.room == 'arena':
        img.blit(temple(),(0,0))
        for x in (25,164,320,476,615):
            lamp(img,x,136,t)
        b=g.boss
        if b.enraged and b.hp:
            for j in range(18):
                f = (t*1.6+j*.29)%1
                u = int(b.x+sin(5*j+f)*49)
                v = int(b.y-f*128)
                rect(img,'#ffb32f' if j%2 else '#ff4a26',(u,v,2,4))
            label(img,'RAGE',round(b.x),round(b.y)-145,'#ffb642',center=True)
        for x,v in b.waves:
            for k in range(4):
                u=x-k*5*(1 if v>0 else -1)
                polygon(img,'#ff842f' if b.enraged else '#62f9ed',[(u-5,GROUND),(u+2,GROUND-30+k*6),(u+7,GROUND)])
        ellipse(img,'#14223a',(b.x-80,GROUND-3,160,6))
        if b.phase=='windup':
            line(img,'#ff6935',(b.x,GROUND-2),(ARENA_WIDTH-26 if b.facing>0 else 26,GROUND-2),3)
            label(img,b.attack.upper(),round(b.x),round(b.y)-168,GOLD,center=True)
        if b.phase=='stunned':
            label(img,'STUNNED',round(b.x),round(b.y)-126,GOLD,center=True)
        draw_knight(img,b,t)
    elif g.room == 'tavern':
        img.blit(interior(),(0,0))
        for x in (112,155,201,302,444):
            lamp(img,x,89,t)
        for x in range(352,392,4):
            h=16+int(sin(t*8+x)*7)
            polygon(img,'#ef5d2f',[(x-4,220),(x+2,208-h),(x+5,220)])
            polygon(img,'#ffca4a',[(x-4,220),(x+2,223-h),(x+5,220)])
        villager(img,156,231,False)
        villager(img,397,231,True)
    else:
        for i in g.world.islands:
            if not i.site:
                continue
            x,y=i.center+224-round(g.camera_x),i.top+183-round(g.camera_y)
            if i.site=='tavern':
                img.blit(inn(),(x-140,y-155))
                for u in (-26,26):
                    lamp(img,x+u,y-43,t)
            elif i.site=='summit':
                portal(img,x,y,t,g.pack.dragon,True)
                for d in (-1,1):
                    for k in range(4):
                        winter.crystal(img,x+d*(70+k*10),y,76-k*15,d*(14+k*2))
            elif i.site=='portal':
                portal(img,x,y,t,g.pack.victory)
            if i.is_checkpoint:
                px = x if i.site=='checkpoint' else x-(i.center-i.left)+8
                lit = i.center in g.checkpoints
                color = '#5bf9e7' if lit else GOLD
                line(img,DARK,(px,y),(px,y-67),5)
                line(img,'#ffdea4',(px,y-1),(px,y-67),2)
                circle(img,color,(px,y-68),4)
                dy=round(3*sin(t*4))
                polygon(img,DARK,[(px,y-65),(px+35,y-65+dy),(px+27,y-54+dy),(px+35,y-43+dy),(px,y-43)])
                polygon(img,color,[(px+2,y-63),(px+31,y-63+dy),(px+24,y-54+dy),(px+31,y-45+dy),(px+2,y-45)])
                polygon(img,DARK,[(px+14,y-60),(px+18,y-54),(px+14,y-48),(px+10,y-54)])
                if i.site=='checkpoint':
                    panel(img,(px-50,y-95,100,17))
                    label(img,f'{abs(i.center)//16}m   CAMP',px,y-90,color,center=True)



def draw_travel(img,g):
    shade = pg.Surface(img.get_size(),pg.SRCALPHA)
    shade.fill((12,17,45,158))
    img.blit(shade,(0,0))
    panel(img,(98,15,316,252))
    label(img,'TELEPORT',256,28,GOLD,2,True)
    route = 'LEFT' if g.travel_side < 0 else 'RIGHT'
    label(img,'A / D    ' + route + ' ROUTE',256,49,'#83ecff',center=True)
    stops = g.destinations()
    first = max(0,min(g.selection - 4,len(stops)-10))
    for j,(m,name) in enumerate(stops[first:first+10],first):
        y = 64 + (j-first)*17
        selected = j==g.selection
        rect(img,'#476181' if selected else DARK,(112,y,288,16),border_radius=3)
        if j<10:
            key(img,str((j+1)%10),119,y+1)
        label(img,name,147,y+6,GOLD if selected else WHITE)
        label(img,f'{m}m',337,y+6,'#a8f4ff')
        if m and m*16*g.travel_side == g.checkpoint:
            polygon(img,GOLD,[(315,y+5),(325,y+8),(315,y+12)])
    if first+10 < len(stops):
        polygon(img,GOLD,[(248,235),(263,235),(256,239)])
    if first:
        polygon(img,GOLD,[(248,62),(263,62),(256,58)])
    label(img,'W/S SELECT    E TRAVEL    ESC BACK',256,246,WHITE,center=True)


def draw_menu(img,g):
    shade = pg.Surface(img.get_size(),pg.SRCALPHA)
    shade.fill((19,10,26,158))
    img.blit(shade,(0,0))
    board = g.menu=='QUEST BOARD'
    panel(img,(98,39,316,222))
    label(img,g.menu,256,51,GOLD,2,True)
    speech = DIALOGUE[g.menu]
    label(img,speech[g.dialogue % len(speech)],256,76,WHITE,center=True)
    label(img,f'{g.pack.gold} GOLD',256,91,GOLD,center=True)
    rows=[]
    if board:
        for name,value,goal,pay in g.pack.quests(g):
            status='CLAIMED' if name in g.pack.claimed else f'+{pay} G'
            rows.append((name, f'{min(value,goal)}/{goal}',status,value>=goal))
    else:
        for name,cost,desc in SHOPS[g.menu]:
            rows.append((name,'',f'{cost} G',g.pack.gold>=cost))
    for i,(name,progress,price,ready) in enumerate(rows):
        y=105+i*(22 if board else 38)
        rect(img,'#476181' if i==g.selection else DARK,(111,y,290,20),border_radius=3)
        if i==g.selection:
            polygon(img,GOLD,[(116,y+5),(121,y+10),(116,y+15)])
        label(img,name,127,y+6)
        if progress:
            label(img,progress,279,y+6)
        else:
            label(img,SHOPS[g.menu][i][2],128,y+24,'#a9d8da')
        label(img,price,342,y+6,GOLD if ready else '#a7b3c9')
    if g.notice_time>0:
        label(img,g.notice,256,221,GOLD,center=True)
    label(img,'W/S SELECT   E CLAIM   ESC BACK' if board else 'W/S SELECT   E BUY   T TALK   ESC BACK',256,242,WHITE,center=True)


def draw_adventure_ui(img,g):
    p=g.pack
    if g.menu:
        if g.menu == 'TELEPORT':
            draw_travel(img,g)
        else:
            draw_menu(img,g)
        return
    if g.boss and not g.room and not g.boss.hp:
        draw_reward(img, g.boss)
        return
    if g.boss and not g.room:
        b=g.boss
        panel(img,(105,253,302,23))
        label(img,'LAVA GOLEM',114,261,GOLD)
        rect(img,INK,(182,260,150,9))
        rect(img,'#ff9542' if not b.hot else '#ff503c',(183,261,max(1,round(148*b.hp/b.max_hp)),7))
        label(img,f'{b.hp}/{b.max_hp} HP',339,261,WHITE)
        return
    if g.room and g.boss:
        b=g.boss
        img = img.subsurface(((img.get_width()-512)//2,img.get_height()-288,512,288))
        panel(img,(78,258,356,23))
        label(img,b.name,87,266,GOLD)
        rect(img,INK,(142,265,200,9))
        rect(img,'#6dfaff' if g.room=='summit' else '#ff7250',(143,266,max(int(b.hp > 0), round(198*b.hp/b.max_hp)),7))
        label(img, f'{b.hp}/{b.max_hp} HP',349,266,WHITE)
        if b.hp<=0:
            draw_reward(img, b)
    place=g.nearby()
    text=''
    if place:
        text={'SUMMIT':'E   FACE RIMEWING','TAVERN':'E   ENTER LANTERN INN','PORTAL':'E   ENTER TEMPLE','MIRA':'E   TALK TO MIRA',
              'BRAM':'E   TALK TO BRAM','QUEST BOARD':'E   QUEST BOARD','EXIT':'E   LEAVE INN'}[place]
        if place=='SUMMIT' and p.dragon:
            text='PEAK CLEARED'
        if place=='PORTAL' and p.victory:
            text='TEMPLE CLEARED'
    elif g.room=='tavern':
        text='A/D   WALK TO A MERCHANT OR THE BOARD'
    elif not g.room:
        here=abs(g.x)/16
        bridge = g.world.bridges.get(bridge_number(g.x))
        if bridge and abs(g.x-bridge.deck.center)<320:
            text = ('BRIDGE DOWN   DOUBLE JUMP' if bridge.state=='broken'
                    else f'OLD BRIDGE   {abs(bridge.deck.center)//16}m')
        elif abs(here-FORGE//16)<40 and not g.pack.golem:
            text=f'LAVA GOLEM   {FORGE//16}m'
        elif abs(here-VOLCANO//16)<40 and p.dragon and not p.dark_lich:
            text='DARK LICH   2500m'
        elif g.floor and g.floor.site=='ridge':
            text='LICH GUARD    CLIMB TO THE DRAGON GATE'
        elif abs(here-SUMMIT//16)<60:
            text=f'DRAGON GATE   {SUMMIT//16}m'
        elif here<1030 and (abs(here-750)<60 or abs(here-1000)<60):
            text='LANTERN INN   750m' if here<875 else 'TEMPLE GATE   1000m'
    if g.notice_time>0 and not (place and g.notice.startswith('CHECKPOINT')):
        text=g.notice
    if text:
        w=20+6*len(text)
        panel(img,(256-w//2,240,w,21))
        label(img,text,256,247,GOLD,center=True)
