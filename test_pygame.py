import pygame
import random
import sys
import os

pygame.init()

WIDTH, HEIGHT = 1366, 768
GROUND_Y = HEIGHT - 80
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ayushman Runner")
clock = pygame.time.Clock()


def load_image(path):
    if not os.path.exists(path):
        print("❌ Missing File:", path)
        sys.exit()
    return pygame.image.load(path)
 
def remove_background(surface):
    surf = surface.convert()
    key = surf.get_at((0, 0))
    surf.set_colorkey(key)
    return surf.convert_alpha()

def scale_to_height(surface, h):
    w = int(surface.get_width() * (h / surface.get_height()))
    return pygame.transform.smoothscale(surface, (w, h))


background = load_image("nature1.jpg")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

char_sheet = remove_background(load_image("game develpoment.jpg"))
sheet_w = char_sheet.get_width() // 2
sheet_h = char_sheet.get_height()

female_raw = char_sheet.subsurface((0, 0, sheet_w, sheet_h))
male_raw   = char_sheet.subsurface((sheet_w, 0, sheet_w, sheet_h))

PLAYER_H = 180
female = scale_to_height(female_raw, PLAYER_H)
male   = scale_to_height(male_raw,   PLAYER_H)

current_player = male

player_x = 120
player_y = GROUND_Y - PLAYER_H
gravity = 1
jump_power = 20
vertical_speed = 0
is_jumping = False

move_speed = 6
lives = 2


monster_sheet = remove_background(load_image("enemy_sheet.jpg"))
MON_COLS = 5
m_w = monster_sheet.get_width() // MON_COLS
m_h = monster_sheet.get_height()

monster_images = []
for i in range(MON_COLS):
    part = monster_sheet.subsurface((i * m_w, 0, m_w, m_h))
    monster_images.append(scale_to_height(part, 140))

monsters = []
monster_timer = 0

def spawn_monster():
    img = random.choice(monster_images)
    rect = img.get_rect()
    rect.x = WIDTH + random.randint(50, 250)
    rect.y = GROUND_Y - rect.height
    speed = random.randint(6, 10)
    return {"img": img, "rect": rect, "speed": speed}

pw_sheet = remove_background(load_image("8826519.jpg"))
PW_COLS, PW_ROWS = 3, 2
pw_w = pw_sheet.get_width() // PW_COLS
pw_h = pw_sheet.get_height() // PW_ROWS

def crop_pw(r, c):
    sub = pw_sheet.subsurface((c * pw_w, r * pw_h, pw_w, pw_h))
    return scale_to_height(sub, 44)

POWERUPS = {
    "shield": crop_pw(0, 0),
    "star":   crop_pw(0, 1),
    "heart":  crop_pw(0, 2),
    "light":  crop_pw(1, 0),
    "gem":    crop_pw(1, 1),
    "coin":   crop_pw(1, 2),
}

power = None
power_spawn_time = 0

def spawn_power():
    kind = random.choice(list(POWERUPS.keys()))
    img = POWERUPS[kind]
    rect = img.get_rect()
    rect.x = WIDTH + random.randint(200, 400)
    rect.y = GROUND_Y - 120
    speed = random.randint(5, 8)
    return {"kind": kind, "img": img, "rect": rect, "speed": speed}

shield_active = False
invincible = False
invincible_until = 0
boost_speed = False
boost_until = 0


score = 0
WIN_SCORE = 20


MENU, INSTRUCTIONS, PLAYING, GAME_OVER, WIN = 0, 1, 2, 3, 4
state = MENU

font = pygame.font.Font(None, 36)
bigfont = pygame.font.Font(None, 84)


music_file = "Bellhart.mp3"
if os.path.exists(music_file):
    pygame.mixer.music.load(music_file)
    pygame.mixer.music.set_volume(4)
    pygame.mixer.music.play(-1)


while True:
  
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        
        if event.type == pygame.KEYDOWN:
            if state == MENU:
                if event.key == pygame.K_1:
                    state = PLAYING
                elif event.key == pygame.K_2:
                    state = INSTRUCTIONS
                elif event.key == pygame.K_3:
                    pygame.quit()
                    sys.exit()

           
            if state == INSTRUCTIONS:
                if event.key == pygame.K_ESCAPE:
                    state = MENU

           
            if state != PLAYING and event.key == pygame.K_r:
                current_player = male
                player_x = 120
                player_y = GROUND_Y - PLAYER_H
                lives = 2
                score = 0
                monsters = []
                power = None
                shield_active = False
                invincible = False
                boost_speed = False
                state = PLAYING

          
            if event.key == pygame.K_m:
                current_player = male
            if event.key == pygame.K_f:
                current_player = female

           
            if event.key == pygame.K_SPACE and not is_jumping and state == PLAYING:
                is_jumping = True
                vertical_speed = -jump_power

    if state == MENU:
        screen.fill((20, 20, 20))

        title = bigfont.render("Ayushman Runner", True, (0, 200, 255))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 120))

        screen.blit(font.render("1. Start Game", True, (255,255,255)), (WIDTH//2 - 100, 260))
        screen.blit(font.render("2. How to Play", True, (255,255,255)), (WIDTH//2 - 100, 300))
        screen.blit(font.render("3. Exit", True, (255,255,255)), (WIDTH//2 - 100, 340))

        pygame.display.flip()
        clock.tick(FPS)
        continue

   
    if state == INSTRUCTIONS:
        screen.fill((10, 10, 30))

        head = bigfont.render("How to Play", True, (255,255,255))
        screen.blit(head, (WIDTH//2 - head.get_width()//2, 80))

        lines = [
            "- SPACE to Jump",
            "- A and D to move left/right",
            "- Avoid monsters",
            "- Collect powerups",
            "- F = Female, M = Male"
        ]

        y = 200
        for line in lines:
            screen.blit(font.render(line, True, (200,200,200)), (200, y))
            y += 40

        screen.blit(font.render("Press ESC to return", True, (255,255,0)),
                    (WIDTH//2 - 160, HEIGHT - 100))

        pygame.display.flip()
        clock.tick(FPS)
        continue


    if state == PLAYING:
        keys = pygame.key.get_pressed()
        speed_now = move_speed * (2 if boost_speed else 1)

        if keys[pygame.K_a]:
            player_x -= speed_now
        if keys[pygame.K_d]:
            player_x += speed_now

        player_x = max(0, min(player_x, WIDTH - current_player.get_width()))

        if is_jumping:
            player_y += vertical_speed
            vertical_speed += gravity

            floor = GROUND_Y - current_player.get_height()
            if player_y >= floor:
                player_y = floor
                is_jumping = False

        monster_timer += 0.5
        if monster_timer > 70:
            monsters.append(spawn_monster())
            monster_timer = 0

        player_rect = pygame.Rect(player_x, player_y,
                                  current_player.get_width(),
                                  current_player.get_height())

        updated_monsters = []
        for m in monsters:
            m["rect"].x -= m["speed"] * (2 if boost_speed else 1)

            if m["rect"].right < 0:
                score += 1
            else:
                if player_rect.colliderect(m["rect"]):
                    if not invincible:
                        if shield_active:
                            shield_active = False
                        else:
                            lives -= 1
                            if lives <= 0:
                                state = GAME_OVER
                    continue
                updated_monsters.append(m)

        monsters = updated_monsters

        now = pygame.time.get_ticks()

        if power is None and now > power_spawn_time:
            power = spawn_power()

        if power:
            power["rect"].x -= power["speed"]

            if player_rect.colliderect(power["rect"]):
                kind = power["kind"]

                if kind == "shield":
                    shield_active = True
                elif kind == "star":
                    invincible = True
                    invincible_until = now + 5000
                elif kind == "heart":
                    lives += 1
                elif kind == "light":
                    boost_speed = True
                    boost_until = now + 5000
                elif kind == "gem":
                    score += 4
                elif kind == "coin":
                    score += 2

                power = None
                power_spawn_time = now + 3000

            if power and power["rect"].right < 0:
                power = None
                power_spawn_time = now + 3000

        if invincible and now > invincible_until:
            invincible = False
        if boost_speed and now > boost_until:
            boost_speed = False

        if score >= WIN_SCORE:
            state = WIN


    screen.blit(background, (0, 0))
    pygame.draw.line(screen, (100, 100, 100), (0, GROUND_Y), (WIDTH, GROUND_Y), 4)

    for m in monsters:
        screen.blit(m["img"], m["rect"])

    if power:
        screen.blit(power["img"], power["rect"])

    screen.blit(current_player, (player_x, player_y))

    if shield_active:
        pygame.draw.rect(screen, (0,200,255),
                         current_player.get_rect(topleft=(player_x, player_y)),
                         3, border_radius=6)

    if invincible:
        cx = player_x + current_player.get_width()//2
        cy = player_y + current_player.get_height()//2
        pygame.draw.circle(screen, (255,230,120), (cx,cy),
                           current_player.get_width()//2 + 10, 3)

    screen.blit(font.render(f"Score: {score}/{WIN_SCORE}", True, (255,255,255)), (15, 15))
    screen.blit(font.render(f"Lives: {lives}", True, (255,150,150)), (15, 45))



    if state == GAME_OVER:
        t = bigfont.render("Devesh Sir Need Help", True, (255,80,80))
        screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 - 80))

        msg = font.render("Press R to Restart", True, (255,255,255))
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))

    if state == WIN:
        t = bigfont.render("Devesh Sir We won!", True, (140,255,140))
        screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 - 80))

        msg = font.render("Press R to Restart", True, (255,255,255))
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))

    pygame.display.flip()
    clock.tick(FPS)
