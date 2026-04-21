import cv2
import mediapipe as mp
import pygame
import sys
import random
import time
import os
from tkinter import Tk
from tkinter.filedialog import askopenfilename

GRID = 3

pygame.init()
clock = pygame.time.Clock()

info = pygame.display.Info()
WIDTH = info.current_w - 100
HEIGHT = info.current_h - 100
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Puzzle Game")

SIZE = min(WIDTH, HEIGHT)
font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 72)

# ---------- BUTTON ----------
def draw_button(rect, text):
    mouse = pygame.mouse.get_pos()
    color = (0,150,255)
    if rect.collidepoint(mouse):
        color = (0,200,255)
    pygame.draw.rect(screen, color, rect, border_radius=10)
    txt = font.render(text, True, (255,255,255))
    screen.blit(txt, txt.get_rect(center=rect.center))

# ---------- EXIT CONFIRM ----------
def confirm_exit():
    yes = pygame.Rect(WIDTH//2-150, HEIGHT//2, 120, 60)
    no = pygame.Rect(WIDTH//2+30, HEIGHT//2, 120, 60)

    while True:
        screen.fill((30,30,50))
        screen.blit(font.render("Exit Game?", True, (255,255,255)),
                    (WIDTH//2-90, HEIGHT//2-80))
        draw_button(yes,"Yes")
        draw_button(no,"No")
        pygame.display.update()

        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type==pygame.MOUSEBUTTONDOWN:
                if yes.collidepoint(e.pos): return True
                if no.collidepoint(e.pos): return False

# ---------- USER INFO ----------
def user_info():
    name, age = "", ""
    active = "name"

    name_box = pygame.Rect(WIDTH//2-150, HEIGHT//2-80, 300, 50)
    age_box = pygame.Rect(WIDTH//2-150, HEIGHT//2, 300, 50)
    start_btn = pygame.Rect(WIDTH//2-100, HEIGHT//2+100, 200, 60)

    while True:
        screen.fill((20,20,40))
        screen.blit(big_font.render("Enter Details", True, (255,255,0)),
                    (WIDTH//2-200, HEIGHT//4))

        pygame.draw.rect(screen,(255,255,255),name_box,2)
        pygame.draw.rect(screen,(255,255,255),age_box,2)

        screen.blit(font.render("Name: "+name,True,(255,255,255)),
                    (name_box.x+10,name_box.y+10))
        screen.blit(font.render("Age: "+age,True,(255,255,255)),
                    (age_box.x+10,age_box.y+10))

        draw_button(start_btn,"Start Game")
        pygame.display.update()

        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                pygame.quit(); sys.exit()

            if e.type==pygame.MOUSEBUTTONDOWN:
                if name_box.collidepoint(e.pos): active="name"
                elif age_box.collidepoint(e.pos): active="age"
                elif start_btn.collidepoint(e.pos) and name and age:
                    return name, age

            if e.type==pygame.KEYDOWN:
                if active=="name":
                    if e.key==pygame.K_BACKSPACE: name=name[:-1]
                    else: name+=e.unicode
                else:
                    if e.key==pygame.K_BACKSPACE: age=age[:-1]
                    elif e.unicode.isdigit(): age+=e.unicode

# ---------- MENU ----------
def menu():
    cam = pygame.Rect(WIDTH//2-200, HEIGHT//2-80, 400, 70)
    rnd = pygame.Rect(WIDTH//2-200, HEIGHT//2+10, 400, 70)
    upl = pygame.Rect(WIDTH//2-200, HEIGHT//2+100, 400, 70)

    while True:
        screen.fill((20,20,40))
        screen.blit(big_font.render("PUZZLE GAME", True, (255,255,0)),
                    (WIDTH//2-250, HEIGHT//4))

        draw_button(cam,"Camera")
        draw_button(rnd,"Random")
        draw_button(upl,"Upload")
        pygame.display.update()

        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type==pygame.MOUSEBUTTONDOWN:
                if cam.collidepoint(e.pos): return "camera"
                if rnd.collidepoint(e.pos): return "random"
                if upl.collidepoint(e.pos): return "upload"

# ---------- CAMERA ----------
def camera_capture():
    cap=cv2.VideoCapture(0)
    btn=pygame.Rect(WIDTH//2-100, HEIGHT-80,200,60)

    while True:
        ret,frame=cap.read()
        if not ret: continue

        frame=cv2.flip(frame,1)
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        surf=pygame.image.frombuffer(rgb.tobytes(),rgb.shape[1::-1],"RGB")
        surf=pygame.transform.scale(surf,(WIDTH,HEIGHT))

        screen.blit(surf,(0,0))
        draw_button(btn,"Capture")
        pygame.display.update()

        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                cap.release(); pygame.quit(); sys.exit()
            if e.type==pygame.MOUSEBUTTONDOWN:
                if btn.collidepoint(e.pos):
                    cv2.imwrite("photo.jpg",frame)
                    cap.release()
                    return "photo.jpg"

# ---------- RANDOM ----------
def random_image():
    folders=["images/animals","images/flowers","images/nature"]
    files=[]
    for f in folders:
        if os.path.exists(f):
            for i in os.listdir(f):
                files.append(os.path.join(f,i))

    if not files: return None
    path=random.choice(files)

    img=pygame.image.load(path)
    img=pygame.transform.scale(img,(WIDTH,HEIGHT))
    start=time.time()

    while True:
        screen.blit(img,(0,0))
        sec=6-int(time.time()-start)
        screen.blit(font.render(f"Starting in {sec}",True,(255,255,255)),
                    (WIDTH//2-120,HEIGHT-60))
        pygame.display.update()

        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                pygame.quit(); sys.exit()

        if time.time()-start>=6:
            return path

# ---------- GAME ----------
def game(path,name,age):
    img=cv2.imread(path)
    if img is None: return

    h,w,_=img.shape
    ph,pw=h//GRID,w//GRID

    pieces=[]
    for i in range(GRID):
        for j in range(GRID):
            part=img[i*ph:(i+1)*ph,j*pw:(j+1)*pw]
            surf=pygame.image.frombuffer(part.tobytes(),part.shape[1::-1],"BGR")
            surf=pygame.transform.scale(surf,(SIZE//GRID,SIZE//GRID))
            pieces.append(surf)

    pos=[(j*(SIZE//GRID),i*(SIZE//GRID)) for i in range(GRID) for j in range(GRID)]
    correct=pos.copy()
    random.shuffle(pos)

    locked=[False]*len(pieces)
    selected=None
    start=time.time()

    mp_hands=mp.solutions.hands
    hands=mp_hands.Hands(max_num_hands=1)
    cap=cv2.VideoCapture(0)

    back_btn=pygame.Rect(20,20,100,40)

    while True:
        for e in pygame.event.get():
            if e.type==pygame.QUIT:
                cap.release(); pygame.quit(); sys.exit()
            if e.type==pygame.MOUSEBUTTONDOWN:
                if back_btn.collidepoint(e.pos):
                    if confirm_exit():
                        cap.release()
                        return "exit"

        ret,frame=cap.read()
        if not ret: continue

        frame=cv2.flip(frame,1)
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        res=hands.process(rgb)

        fx,fy=None,None
        if res.multi_hand_landmarks:
            lm=res.multi_hand_landmarks[0]
            h_cam,w_cam,_=frame.shape
            fx=int(lm.landmark[8].x*w_cam)
            fy=int(lm.landmark[8].y*h_cam)

        screen.fill((0,0,0))
        screen.blit(font.render(f"{name}",True,(0,255,0)),(20,70))
        screen.blit(font.render(f"Time: {int(time.time()-start)}s",True,(255,255,255)),(WIDTH-200,20))

        ox=(WIDTH-SIZE)//2
        oy=(HEIGHT-SIZE)//2

        for i,p in enumerate(pieces):
            x,y=pos[i]
            screen.blit(p,(x+ox,y+oy))

        draw_button(back_btn,"Back")

        if fx and fy:
            fx=int(fx*SIZE/w_cam)+ox
            fy=int(fy*SIZE/h_cam)+oy

            for i,(px,py) in enumerate(pos):
                if px+ox<fx<px+ox+SIZE//GRID and py+oy<fy<py+oy+SIZE//GRID:
                    if not locked[i]: selected=i

        if selected!=None and fx and fy and not locked[selected]:
            pos[selected]=(fx-ox-(SIZE//GRID)//2,fy-oy-(SIZE//GRID)//2)

        for i in range(len(pieces)):
            if not locked[i]:
                cx,cy=correct[i]
                px,py=pos[i]
                if abs(px-cx)<40 and abs(py-cy)<40:
                    pos[i]=(cx,cy)
                    locked[i]=True

        # -------- WIN --------
        if all(locked):
            cap.release()
            total=int(time.time()-start)

            best=None
            if os.path.exists("score.txt"):
                with open("score.txt","r") as f:
                    try: best=int(f.read())
                    except: best=None

            if best is None or total<best:
                best=total
                with open("score.txt","w") as f:
                    f.write(str(best))

            # show result
            while True:
                screen.fill((20,20,40))

                screen.blit(big_font.render("CONGRATULATIONS!",True,(255,255,0)),
                            (WIDTH//2-300,HEIGHT//2-150))

                screen.blit(font.render(f"{name}",True,(0,255,255)),
                            (WIDTH//2-80,HEIGHT//2-60))

                screen.blit(font.render(f"Time: {total}s",True,(255,255,255)),
                            (WIDTH//2-80,HEIGHT//2))

                screen.blit(font.render(f"Best: {best}s",True,(0,255,0)),
                            (WIDTH//2-80,HEIGHT//2+40))

                restart=pygame.Rect(WIDTH//2-150,HEIGHT//2+100,300,60)
                exitb=pygame.Rect(WIDTH//2-150,HEIGHT//2+180,300,60)

                draw_button(restart,"Restart")
                draw_button(exitb,"Exit")

                pygame.display.update()

                for e in pygame.event.get():
                    if e.type==pygame.QUIT:
                        pygame.quit(); sys.exit()
                    if e.type==pygame.MOUSEBUTTONDOWN:
                        if restart.collidepoint(e.pos): return "restart"
                        if exitb.collidepoint(e.pos): return "exit"

        pygame.display.update()
        clock.tick(30)

# ---------- MAIN ----------
name,age=user_info()

while True:
    c=menu()

    if c=="camera":
        path=camera_capture()
        result=game(path,name,age)

    elif c=="upload":
        Tk().withdraw()
        p=askopenfilename()
        if p:
            result=game(p,name,age)

    elif c=="random":
        p=random_image()
        if p:
            result=game(p,name,age)

    if result=="restart":
        continue
    elif result=="exit":
        continue