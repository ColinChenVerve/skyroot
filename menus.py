"""Title screen, equipment preview and boss loot banners at native resolution."""
from functools import lru_cache
from math import sin, cos, tau
import pygame as pg
from pygame.draw import line, polygon, rect, ellipse
from adventure import HAMMER, FURY, GAUNTLETS
from art import hero, terrain, star, frost_helm, draw_hammer, lava_fist
from interface import label, lettering, panel, WHITE, GOLD
from world import Island, DIFFICULTIES, WIDTH, HEIGHT

ICE = '#86f7ff'
MUTED = '#adc7df'
INK = '#151d38'
ITEMS = (HAMMER, FURY, GAUNTLETS)
BAG_KEYS = (pg.K_TAB, pg.K_b)
TITLE_ROWS = [pg.Rect(55, 108 + 38*i, 218, 31) for i in range(3)]
BAG_ROWS = [pg.Rect(192, 60 + 49*i, 258, 46) for i in range(len(ITEMS))]
BACK = pg.Rect(57, 223, 59, 20)


@lru_cache(maxsize=1)
def title_art():
    img = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
    cliff = pg.transform.flip(terrain(Island(0,0,144,0,42)), True, False)
    img.blit(pg.transform.scale_by(cliff, 2), (303-144, 214-264))
    for ox,oy in ((0,6),(0,-3),(-3,0),(3,0),(-3,5),(3,5)):
        img.blit(lettering('SKYROOT',INK,6),(41+ox,36+oy))
    img.blit(lettering('SKYROOT','#9c3d30',6),(41,39))
    for y, color in [(0,'#fffde3'), (5,'#fff6a5'), (21,'#ffdb54'), (32,'#ffac34'), (39,'#ff7b32')]:
        img.blit(lettering('SKYROOT',color,6),(41,36+y),(0,y,246,42-y))
    return img


def portrait(img, pack, x, y, scale, t, facing):
    sprite = pg.Surface((72, 34), pg.SRCALPHA)
    sprite.blit(hero(0, 1, t % 4 > 3.85, pack.helmet, pack.gauntlets), (14,2))
    if pack.hammer:
        draw_hammer(sprite,(41,25),(59,11))
    if facing < 0:
        sprite = pg.transform.flip(sprite,True,False)
    img.blit(pg.transform.scale_by(sprite,scale), (x-36*scale,y-32*scale))


@lru_cache(maxsize=6)
def icon(item, locked=False):
    img = pg.Surface((42, 42), pg.SRCALPHA)
    if item == HAMMER:
        draw_hammer(img, (5,36), (26,15))
    elif item == GAUNTLETS:
        fist = pg.transform.scale_by(lava_fist(),2)
        img.blit(fist,(2,14))
        img.blit(fist,(21,7))
    else:
        helmet = pg.transform.scale_by(frost_helm(),1.5)
        img.blit(helmet,helmet.get_rect(center=(21,21)))
    if locked:
        img.fill('#706884', special_flags=pg.BLEND_RGB_MULT)
    return img


def draw_title(img, game, sky, selection, started, t):
    sky.draw(img, -280, 0, t)
    img.blit(title_art(), (0,0))
    x = 388 if game.pack.hammer else 367
    ellipse(img, '#528238', (x-33,211,66,8))
    portrait(img, game.pack, x,214,3,t,-1)
    for i in range(18):
        x, y = round(300+(i*37+t*6)%220), round(203-(i*47+t*12)%168)
        rect(img,'#fffebb',(x,y,1+i%2,2))
    star(img, 317, round(77+4*sin(2*t)))
    for i, box in enumerate(TITLE_ROWS):
        selected = i == selection
        rect(img, INK, box.move(0,3),border_radius=5)
        rect(img, WHITE if selected else '#6092a8', box,border_radius=5)
        rect(img, '#ffd75b' if selected else '#243857', box.inflate(-4,-4),border_radius=4)
        color = INK if selected else WHITE
        if selected:
            star(img,box.left-14+round(2*sin(t*4)),box.centery)
        if i == 1:
            label(img,'DIFFICULTY',box.x+14,box.y+12,color)
            label(img,game.difficulty,box.x+150,box.y+12,INK if selected else ICE,center=True)
            for x,d in ((box.x+103,-1),(box.right-21,1)):
                polygon(img,color,[(x,box.y+11),(x+d*5,box.y+15),(x,box.y+19)])
        else:
            title = ('RESUME' if started else 'START') if i == 0 else 'INVENTORY'
            label(img,title,box.centerx,box.y+9,color,2,True)
    help_text = {'EASY':'DOUBLE DAMAGE + LONGER PROTECTION',
                 'NORMAL':'STANDARD DAMAGE AND PROTECTION',
                 'HARD':'SHORTER PROTECTION AFTER HITS'}[game.difficulty]
    if selection != 1:
        help_text = 'W/S SELECT    ENTER CONFIRM'
    label(img,help_text,164,235,INK,center=True)


def draw_bag(img, game, selection, t):
    tint = pg.Surface(img.get_size(),pg.SRCALPHA)
    tint.fill((8,13,35,177))
    img.blit(tint,(0,0))
    p = game.pack
    panel(img,(42,24,428,237))
    label(img,'INVENTORY',62,40,GOLD,2)
    label(img,f'{p.gold} GOLD',401,44,GOLD,center=True)
    label(img,f'{game.hp}/{p.max_hp} HEARTS',276,44,WHITE,center=True)
    rect(img,INK,(60,68,124,117),border_radius=4)
    x = 108 if p.hammer else 122
    ellipse(img,'#354667',(x-28,153,56,7))
    portrait(img,p,x,156,2,t,1)
    for i, box in enumerate(BAG_ROWS):
        selected = selection == i
        owned = (p.victory,p.dragon,p.golem)[i]
        equipped = (p.hammer,p.helmet,p.gauntlets)[i]
        rect(img,GOLD if selected else '#435a79',box,border_radius=4)
        rect(img,'#334d6b' if selected else INK,box.inflate(-4,-4),border_radius=3)
        img.blit(icon(ITEMS[i],not owned),(box.x+6,box.y+2))
        label(img,ITEMS[i],box.x+56,box.y+7,GOLD if owned else WHITE)
        status = ('EQUIPPED' if equipped else 'EQUIP') if owned else 'LOCKED'
        label(img,status,box.x+194,box.y+7,ICE if owned else MUTED)
        label(img,('12 DAMAGE  /  LONGEST REACH', '+2 MAX HEARTS', '+4 MELEE DAMAGE')[i],box.x+56,box.y+20,WHITE)
        hint = ('DEFEAT VARGOS AT 1000m','DEFEAT RIMEWING AT 2000m','DEFEAT LAVA GOLEM AT 2900m')[i]
        if owned:
            hint = 'ENTER TO REMOVE' if equipped else 'ENTER TO EQUIP'
        label(img,hint,box.x+56,box.y+32,MUTED)
    weapon = HAMMER if p.hammer else ('STARTER SWORD','COPPER SABER','SUN BLADE')[p.sword]
    label(img,weapon,122,170,GOLD,center=True)
    label(img,f'{p.damage} BASE DAMAGE',122,194,ICE,center=True)
    label(img,f'POTIONS {p.potions}    SHIELD {p.shield}    BLASTER {1+p.blaster}',321,211,ICE,center=True)
    line(img,'#486583',(60,222),(450,222))
    label(img,'ESC BACK',62,229,WHITE)
    label(img,'W/S SELECT    ENTER EQUIP / REMOVE',246,229,MUTED)


def draw_reward(img, boss):
    item, age = boss.loot, boss.dead_time
    x, y = img.get_width()//2, 65 + round(14*min(1,age*5))
    for i in range(30):
        a = i*tau/30
        d = (age*.8+i*.37)%1
        u,v = round(x+cos(a)*(147+42*d)),round(y+sin(a)*(52+30*d))
        if i%5 == 0:
            star(img,u,v)
        else:
            rect(img,WHITE if i%2 else GOLD,(u,v,3,3))
    box = pg.Rect(x-155,y-46,310,92)
    for margin,c in ((0,INK),(4,'#ffad18'),(8,'#fffba9'),(12,'#ffda48'),(18,'#49273c')):
        rect(img,c,box.inflate(-margin,-margin),border_radius=7)
    rect(img,'#ffdb4c',(x-146,y-15,292,33))
    label(img,boss.name+' DEFEATED',x,y-30,WHITE,center=True)
    img.blit(icon(item),(x-131,y-20))
    label(img,item,x+14,y-6,INK,2,True)
    label(img,f'+{boss.reward} GOLD    TAB TO EQUIP',x,y+24,GOLD,center=True)
    for side in (-1,1):
        star(img,x+side*148,y)


class Menus:
    def __init__(self):
        self.title = True
        self.started = self.bag = False
        self.row = self.item = 0

    def handle(self, event, game, frame):
        before = (self.title, self.bag, self.row, self.item, game.difficulty)
        handled = self._handle(event, game, frame)
        after = (self.title, self.bag, self.row, self.item, game.difficulty)
        if before[:2] != after[:2]:
            game.audio_events.append('close' if before[1] and not self.bag else 'confirm')
        elif before[2:] != after[2:]:
            game.audio_events.append('navigate')
        return handled

    def _handle(self, event, game, frame):
        """Consume input on the title and inventory before it reaches combat."""
        key = event.key if event.type == pg.KEYDOWN else None
        if key in BAG_KEYS and not game.menu:
            self.bag = not self.bag
            if self.bag and game.boss and not game.boss.hp:
                self.item = ITEMS.index(game.boss.loot)
            return True
        if not (self.title or self.bag):
            return False
        if key == pg.K_ESCAPE:
            if self.bag:
                self.bag = False
            elif self.started:
                self.title = False
            return True
        rows = BAG_ROWS if self.bag else TITLE_ROWS
        row = self.item if self.bag else self.row
        activate = key in (pg.K_e, pg.K_RETURN, pg.K_SPACE)
        direction = -1 if key in (pg.K_LEFT, pg.K_a) else 1
        if key in (pg.K_w, pg.K_UP, pg.K_s, pg.K_DOWN):
            row = (row + (-1 if key in (pg.K_w, pg.K_UP) else 1)) % len(rows)
        elif event.type in (pg.MOUSEBUTTONDOWN, pg.MOUSEMOTION):
            if frame.width <= 0 or frame.height <= 0:
                return True
            x = (event.pos[0]-frame.left)*WIDTH // frame.width
            y = (event.pos[1]-frame.top)*HEIGHT // frame.height
            activate = event.type == pg.MOUSEBUTTONDOWN and event.button == 1
            if self.bag and activate and BACK.collidepoint(x,y):
                self.bag = False
                return True
            row = next((i for i,r in enumerate(rows) if r.collidepoint(x,y)), None)
            if row is None:
                return True
            direction = -1 if x < rows[row].x + 125 else 1
        if self.bag:
            self.item = row
            if activate:
                game.pack.toggle(game, ITEMS[row])
        else:
            self.row = row
            if row == 1 and (activate or key in (pg.K_LEFT, pg.K_a, pg.K_RIGHT, pg.K_d)):
                i = DIFFICULTIES.index(game.difficulty)
                game.difficulty = DIFFICULTIES[(i+direction) % len(DIFFICULTIES)]
            elif activate and row == 0:
                self.title, self.started = False, True
            elif activate and row == 2:
                self.bag = True
        return True
