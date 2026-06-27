"""Generate all game assets programmatically using pygame."""
import pygame
import os

pygame.init()

ASSETS = "assets/images"
os.makedirs(ASSETS, exist_ok=True)

def save(surf, name):
    pygame.image.save(surf, f"{ASSETS}/{name}.png")
    print(f"Saved {name}.png")

def circle(surf, color, cx, cy, r):
    pygame.draw.circle(surf, color, (cx, cy), r)

def rect(surf, color, x, y, w, h, radius=0):
    if radius:
        pygame.draw.rect(surf, color, (x, y, w, h), border_radius=radius)
    else:
        pygame.draw.rect(surf, color, (x, y, w, h))

def transparent(w=80, h=80):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    return s

# ── WIZARD ──────────────────────────────────────────────────────────────────
def make_wizard():
    s = transparent(80, 90)
    # Robe
    pygame.draw.polygon(s, (80,0,130), [(20,45),(60,45),(68,88),(12,88)])
    # Stars on robe
    for sx,sy in [(30,60),(50,70),(38,80)]:
        pygame.draw.polygon(s, (255,215,0), star_points(sx,sy,5,3))
    # Body/Head
    circle(s,(255,220,177),40,30,18)
    # Eyes
    circle(s,(30,30,180),34,27,3)
    circle(s,(30,30,180),46,27,3)
    # Beard
    pygame.draw.polygon(s,(220,220,220),[(32,38),(48,38),(50,52),(30,52)])
    # Hat
    pygame.draw.polygon(s,(60,0,100),[(40,2),(18,38),(62,38)])
    circle(s,(60,0,100),40,38,12)
    # Hat star
    pygame.draw.polygon(s,(255,215,0), star_points(40,12,5,3))
    # Staff
    rect(s,(139,90,43),13,30,5,55,2)
    circle(s,(255,215,0),15,28,7)
    return s

def star_points(cx,cy,n,r):
    import math
    pts=[]
    for i in range(n*2):
        angle = math.pi*i/n - math.pi/2
        rad = r if i%2 else r*2.2
        pts.append((cx+math.cos(angle)*rad, cy+math.sin(angle)*rad))
    return pts

# ── DRAGON ──────────────────────────────────────────────────────────────────
def make_dragon():
    s = transparent(90, 85)
    # Body
    pygame.draw.ellipse(s,(180,30,30),(15,30,60,42))
    # Head
    pygame.draw.ellipse(s,(200,40,40),(45,10,40,32))
    # Snout
    pygame.draw.ellipse(s,(220,60,60),(72,22,22,14))
    # Eye
    circle(s,(255,220,0),60,18,5)
    circle(s,(0,0,0),60,18,3)
    # Wings
    pygame.draw.polygon(s,(150,20,20),[(20,35),(0,5),(35,28)])
    pygame.draw.polygon(s,(150,20,20),[(65,35),(85,5),(55,28)])
    # Spikes on back
    for i,x in enumerate([25,38,51]):
        pygame.draw.polygon(s,(220,50,50),[(x-5,32),(x,20-i*2),(x+5,32)])
    # Tail
    pygame.draw.polygon(s,(180,30,30),[(18,60),(5,75),(22,72),(15,82)])
    # Legs
    rect(s,(160,25,25),22,68,12,16,4)
    rect(s,(160,25,25),52,68,12,16,4)
    # Claws
    for cx2 in [21,27,32]: circle(s,(100,10,10),cx2,85,3)
    for cx2 in [51,57,62]: circle(s,(100,10,10),cx2,85,3)
    # Flame
    pygame.draw.polygon(s,(255,140,0),[(82,25),(95,18),(90,32)])
    pygame.draw.polygon(s,(255,69,0), [(82,28),(92,24),(88,35)])
    return s

# ── KNIGHT ──────────────────────────────────────────────────────────────────
def make_knight():
    s = transparent(75, 95)
    # Legs
    rect(s,(90,90,100),18,65,16,28,3)
    rect(s,(90,90,100),40,65,16,28,3)
    # Boots
    rect(s,(50,40,30),15,88,20,8,2)
    rect(s,(50,40,30),38,88,20,8,2)
    # Body armor
    pygame.draw.polygon(s,(160,160,175),[(12,42),(63,42),(68,68),(7,68)])
    # Chest cross
    rect(s,(200,200,210),34,46,7,20)
    rect(s,(200,200,210),22,52,30,7)
    # Shoulders
    pygame.draw.ellipse(s,(140,140,155),(5,40,22,16))
    pygame.draw.ellipse(s,(140,140,155),(48,40,22,16))
    # Helmet
    pygame.draw.ellipse(s,(150,150,165),(18,12,38,36))
    rect(s,(130,130,145),18,30,38,14)
    # Visor slit
    rect(s,(40,40,50),22,32,30,5,1)
    # Plume
    pygame.draw.polygon(s,(200,0,0),[(37,12),(25,0),(42,8),(35,0),(48,10)])
    # Shield
    pygame.draw.polygon(s,(180,50,50),[(58,44),(72,44),(72,62),(65,70),(58,62)])
    pygame.draw.polygon(s,(200,200,210),[(62,46),(70,46),(70,60),(66,66),(62,60)])
    # Sword
    rect(s,(192,192,192),3,38,5,42,1)
    rect(s,(160,120,60),0,54,12,7,1)
    circle(s,(255,215,0),5,38,5)
    return s

# ── PRINCESS ────────────────────────────────────────────────────────────────
def make_princess():
    s = transparent(75, 95)
    # Dress
    pygame.draw.polygon(s,(255,105,180),[(14,45),(61,45),(70,93),(5,93)])
    # Dress pattern
    for i in range(3):
        pygame.draw.ellipse(s,(255,150,200),(20+i*14,70,10,8))
    # Body
    rect(s,(255,182,193),18,30,38,18,5)
    # Head
    circle(s,(255,220,177),37,20,18)
    # Hair
    pygame.draw.ellipse(s,(180,100,30),(20,8,34,20))
    pygame.draw.ellipse(s,(180,100,30),(15,14,15,30))
    pygame.draw.ellipse(s,(180,100,30),(44,14,15,30))
    # Eyes
    circle(s,(80,40,100),31,18,3)
    circle(s,(80,40,100),43,18,3)
    # Smile
    pygame.draw.arc(s,(200,80,80),(30,22,14,8),3.9,5.5,2)
    # Crown
    pygame.draw.polygon(s,(255,215,0),[(22,8),(22,2),(28,6),(37,0),(46,6),(52,2),(52,8)])
    for gx,gy in [(24,5),(37,2),(50,5)]:
        circle(s,(255,50,50),gx,gy,3)
    # Arms
    pygame.draw.ellipse(s,(255,182,193),(5,38,14,24))
    pygame.draw.ellipse(s,(255,182,193),(56,38,14,24))
    return s

# ── MAGIC CRYSTAL ────────────────────────────────────────────────────────────
def make_crystal():
    s = transparent(65, 80)
    # Glow
    glow = pygame.Surface((65,80), pygame.SRCALPHA)
    circle(glow,(100,200,255,40),32,40,32)
    s.blit(glow,(0,0))
    # Crystal facets
    pygame.draw.polygon(s,(100,200,255,220),[(32,5),(52,25),(45,70),(19,70),(12,25)])
    pygame.draw.polygon(s,(150,220,255,200),[(32,5),(52,25),(38,55),(32,70),(12,25)])
    pygame.draw.polygon(s,(200,240,255,200),[(32,5),(38,55),(32,70),(19,70)])
    # Sparkles
    for px,py in [(10,20),(55,30),(25,75),(50,65)]:
        pygame.draw.line(s,(255,255,255),( px-4,py),(px+4,py),2)
        pygame.draw.line(s,(255,255,255),(px,py-4),(px,py+4),2)
    return s

# ── POTION ───────────────────────────────────────────────────────────────────
def make_potion():
    s = transparent(60, 75)
    # Bottle body
    pygame.draw.ellipse(s,(80,200,100),(8,30,44,40))
    # Bottle neck
    rect(s,(60,180,80),22,12,16,22,3)
    # Cork
    rect(s,(180,140,80),20,8,20,8,3)
    # Liquid glow
    circle(s,(150,255,150,180),30,48,12)
    # Bubbles
    for bx,by in [(20,42),(36,35),(40,50)]:
        circle(s,(200,255,200,180),bx,by,4)
    # Shine
    pygame.draw.ellipse(s,(255,255,255,180),(14,34,10,6))
    return s

# ── SPELL BOOK ───────────────────────────────────────────────────────────────
def make_spellbook():
    s = transparent(65, 80)
    # Cover
    rect(s,(120,30,30),5,5,55,70,5)
    # Spine
    rect(s,(90,20,20),5,5,10,70,3)
    # Pages
    rect(s,(255,245,220),18,10,38,60,2)
    # Lines
    for ly in range(20,62,8):
        pygame.draw.line(s,(180,160,120),(22,ly),(52,ly),1)
    # Magic symbol on cover
    pygame.draw.polygon(s,(255,215,0), star_points(12,40,6,6))
    # Eye on book
    pygame.draw.ellipse(s,(255,215,0),(28,28,24,16))
    pygame.draw.ellipse(s,(80,0,0),(34,30,12,12))
    circle(s,(0,0,0),40,36,5)
    # Clasp
    rect(s,(200,180,30),53,33,8,14,3)
    return s

# ── BOAT ─────────────────────────────────────────────────────────────────────
def make_boat():
    s = transparent(160, 80)
    # Hull shadow
    pygame.draw.ellipse(s,(60,40,20,100),(8,52,152,24))
    # Hull
    pygame.draw.polygon(s,(139,90,43),[(5,30),(155,30),(145,65),(15,65)])
    # Rim
    rect(s,(100,65,30),5,28,150,8,3)
    # Plank lines
    for lx in [45,85,125]:
        pygame.draw.line(s,(110,70,25),(lx,30),(lx,65),2)
    # Mast
    rect(s,(80,55,20),76,2,8,56)
    # Sail
    pygame.draw.polygon(s,(240,230,200),[(84,5),(128,18),(128,50),(84,50)])
    # Magic sail symbol
    pygame.draw.polygon(s,(180,50,50,200), star_points(106,28,5,8))
    return s

# ── BACKGROUND TILES ─────────────────────────────────────────────────────────
def make_left_bank():
    s = pygame.Surface((320, 600))
    s.fill((34,139,34))
    # Grass texture
    for i in range(0,320,20):
        for j in range(0,600,20):
            shade = (20+i%40, 100+j%60, 20+i%30)
            rect(s, shade, i, j, 10, 10)
    # Castle
    rect(s,(120,100,80),60,80,200,300,5)
    # Castle towers
    for tx in [55,240]:
        rect(s,(100,80,60),tx,50,60,100)
        # Battlements
        for bx in range(tx,tx+60,15):
            rect(s,(90,70,50),bx,40,10,18)
    # Gate
    rect(s,(40,25,15),130,240,60,140)
    pygame.draw.ellipse(s,(40,25,15),(130,230,60,24))
    # Windows
    for wx,wy in [(90,110),(180,110),(90,180),(180,180)]:
        pygame.draw.ellipse(s,(200,220,255),(wx,wy,24,30))
    # Flag
    pygame.draw.line(s,(80,55,20),(160,48),(160,10),3)
    pygame.draw.polygon(s,(200,30,30),[(160,10),(185,18),(160,26)])
    # Trees
    for tx2 in [20,270,30,260]:
        rect(s,(101,67,33),tx2+8,460,6,80)
        pygame.draw.polygon(s,(0,100,0),[(tx2,460),(tx2+22,460),(tx2+11,390)])
        pygame.draw.polygon(s,(0,120,20),[(tx2+2,425),(tx2+20,425),(tx2+11,360)])
    return s

def make_right_bank():
    s = pygame.Surface((320, 600))
    s.fill((60,179,113))
    # Meadow variation
    for i in range(0,320,20):
        for j in range(0,600,20):
            shade = (30+j%30, 130+i%50, 40+j%40)
            rect(s, shade, i, j, 10, 10)
    # Dragon's lair / cave
    pygame.draw.ellipse(s,(50,40,30),(60,200,200,250))
    pygame.draw.ellipse(s,(20,15,10),(80,220,160,200))
    # Cave entrance glow
    pygame.draw.ellipse(s,(255,100,0,150),(110,280,100,80))
    # Stalactites
    for sx in range(90,220,25):
        pygame.draw.polygon(s,(40,30,20),[(sx,220),(sx+10,220),(sx+5,250)])
    # Bones near cave
    for bx in [70,75,180,190]:
        pygame.draw.line(s,(220,210,200),(bx,340),(bx+20,355),4)
        circle(s,(220,210,200),bx,338,6)
    # Trees / forest
    for tx3 in [10,280,15,285]:
        rect(s,(80,50,25),tx3+8,380,6,120)
        pygame.draw.polygon(s,(0,80,20),[(tx3,400),(tx3+22,400),(tx3+11,320)])
    # Skulls
    for skx,sky in [(240,380),(250,395)]:
        circle(s,(200,195,185),skx,sky,14)
        circle(s,(20,20,30),skx-5,sky,4)
        circle(s,(20,20,30),skx+5,sky,4)
        rect(s,(20,20,30),skx-6,sky+8,12,5)
    return s

def make_river():
    s = pygame.Surface((360, 600))
    s.fill((20,80,180))
    # Water shimmer
    import math
    for j in range(0,600,4):
        wave = int(math.sin(j/20)*8)
        shade = (30+wave*3, 100+wave*5, 200+wave*3)
        rect(s, shade, 0, j, 360, 2)
    # Foam/whitecaps
    for i in range(0,600,60):
        for x in [30,90,150,210,270,330]:
            offset = (i//60)%2*30
            pygame.draw.ellipse(s,(200,230,255,150),(x+offset-15,i,30,8))
    return s

# ── BUTTONS & UI ─────────────────────────────────────────────────────────────
def make_button(text, w=180, h=52, color=(80,0,130)):
    s = pygame.Surface((w,h), pygame.SRCALPHA)
    rect(s,color,0,0,w,h,12)
    rect(s,(min(color[0]+40,255),min(color[1]+40,255),min(color[2]+40,255)),0,0,w,4,0)
    return s

# Generate all assets
print("Generating assets...")
save(make_wizard(),   "wizard")
save(make_dragon(),   "dragon")
save(make_knight(),   "knight")
save(make_princess(), "princess")
save(make_crystal(),  "crystal")
save(make_potion(),   "potion")
save(make_spellbook(),"spellbook")
save(make_boat(),     "boat")
save(make_left_bank(),"left_bank")
save(make_right_bank(),"right_bank")
save(make_river(),    "river")

print("All assets generated!")
pygame.quit()
