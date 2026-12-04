import pygame
import sqlite3
import sys
import random

pygame.init()
WIDTH, HEIGHT = 600, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dropper")
clock = pygame.time.Clock()

# barvy
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 50, 50)
BLUE = (50, 100, 200)
GREEN = (50, 200, 50)

font = pygame.font.SysFont(None, 36)
font_large = pygame.font.SysFont(None, 60)


# vytvoří databázi když ještě neexistuje
def init_db():
    conn = sqlite3.connect("dropper.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS scores (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, score INTEGER)")

    # smaže staré duplicity, nechá jen nejlepší cas pro kazdy nick
    cursor.execute("""
        DELETE FROM scores WHERE id NOT IN (
            SELECT MIN(id) FROM scores s1
            WHERE score = (SELECT MAX(score) FROM scores s2 WHERE s2.name = s1.name)
            GROUP BY name
        )
    """)

    # ted uz tam nick nemuze byt dvakrat
    cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_name ON scores(name)")

    conn.commit()
    conn.close()


# uloží score, kazdy nick tam je jen jednou
def save_score(name, score):
    conn = sqlite3.connect("dropper.db")
    cursor = conn.cursor()
    cursor.execute("SELECT score FROM scores WHERE name = ?", (name,))
    old = cursor.fetchone()

    if old is None:
        # nick tam jeste neni
        cursor.execute("INSERT INTO scores (name, score) VALUES (?, ?)", (name, score))
    elif score > old[0]:
        # novy cas je lepsi, prepise se stary
        cursor.execute("UPDATE scores SET score = ? WHERE name = ?", (score, name))
    # kdyz je horsi tak se nic nestane

    conn.commit()
    conn.close()


init_db()

# stavy hry
STATE_MENU = 0
STATE_GAME = 1
STATE_SCORE = 2
STATE_NICK = 3
current_state = STATE_MENU

# nick hráče (max 3 znaky)
nick = ""
znaky = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"

# hráč
player_x = WIDTH // 2
player_y = 150
player_size = 30
player_speed = 6
fall_speed = 4

# platformy (všechny stejně velké)
PLATFORM_W = 150
PLATFORM_H = 20
obstacles = []


def reset_game():
    global player_x, player_y, fall_speed, obstacles
    player_x = WIDTH // 2
    player_y = 150
    fall_speed = 4
    obstacles = []
    # 5 platforem pod sebou, každá 200 níž
    for i in range(5):
        x = random.randint(0, WIDTH - PLATFORM_W)
        obstacles.append({"x": x, "y": 400 + i * 200, "w": PLATFORM_W, "h": PLATFORM_H})


running = True
start_ticks = 0

while running:
    screen.fill(BLACK)

    # události
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if current_state == STATE_MENU:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    # nejdřív se zadá nick
                    nick = ""
                    current_state = STATE_NICK
                elif event.key == pygame.K_2:
                    current_state = STATE_SCORE
                elif event.key == pygame.K_ESCAPE:
                    running = False

        elif current_state == STATE_NICK:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    current_state = STATE_MENU
                elif event.key == pygame.K_BACKSPACE:
                    nick = nick[:-1]
                elif event.key == pygame.K_RETURN:
                    # musí mít aspoň 1 znak
                    if len(nick) > 0:
                        current_state = STATE_GAME
                        reset_game()
                        start_ticks = pygame.time.get_ticks()
                else:
                    # přidá písmeno, max 3
                    if len(event.unicode) == 1 and event.unicode.upper() in znaky:
                        if len(nick) < 3:
                            nick = nick + event.unicode.upper()

        elif current_state == STATE_SCORE or current_state == STATE_GAME:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    current_state = STATE_MENU

    # menu
    if current_state == STATE_MENU:
        title = font_large.render("DROPPER GAME", True, WHITE)
        m1 = font.render("Stiskni 1 - Start hry", True, GREEN)
        m2 = font.render("Stiskni 2 - Zebricek", True, BLUE)
        m3 = font.render("Stiskni ESC - Konec", True, RED)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))
        screen.blit(m1, (WIDTH // 2 - m1.get_width() // 2, 350))
        screen.blit(m2, (WIDTH // 2 - m2.get_width() // 2, 410))
        screen.blit(m3, (WIDTH // 2 - m3.get_width() // 2, 470))

    # zadání nicku
    elif current_state == STATE_NICK:
        t1 = font_large.render("ZADEJ NICK", True, WHITE)
        t2 = font_large.render(nick + "_", True, GREEN)
        t3 = font.render("max 3 znaky, ENTER = start", True, BLUE)
        t4 = font.render("ESC = zpet", True, RED)

        screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, 250))
        screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, 350))
        screen.blit(t3, (WIDTH // 2 - t3.get_width() // 2, 450))
        screen.blit(t4, (WIDTH // 2 - t4.get_width() // 2, 500))

    # žebříček
    elif current_state == STATE_SCORE:
        title = font_large.render("ZEBRICEK", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))

        # vezme 5 nejlepších z databáze
        conn = sqlite3.connect("dropper.db")
        cursor = conn.cursor()
        cursor.execute("SELECT name, score FROM scores ORDER BY score DESC LIMIT 5")
        rows = cursor.fetchall()
        conn.close()

        y_offset = 250
        for i, row in enumerate(rows):
            txt = font.render(str(i + 1) + ". " + row[0] + " - " + str(row[1]) + " s", True, WHITE)
            screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, y_offset))
            y_offset += 50

        back = font.render("ESC - zpet do menu", True, RED)
        screen.blit(back, (WIDTH // 2 - back.get_width() // 2, 700))

    # hra
    elif current_state == STATE_GAME:
        # pohyb do stran
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        # aby hráč nevyjel z okna
        if player_x < 0:
            player_x = 0
        if player_x > WIDTH - player_size:
            player_x = WIDTH - player_size

        # platformy jedou nahoru, takže to vypadá že hráč padá
        for obs in obstacles:
            obs["y"] -= fall_speed

        # když platforma zmizí nahoře, dám ji dolů
        nejnizsi = 0
        nejnizsi_x = 0
        for obs in obstacles:
            if obs["y"] > nejnizsi:
                nejnizsi = obs["y"]
                nejnizsi_x = obs["x"]

        # čím rychlejší pád, tím větší mezera mezi platformami
        mezera = 200 + int((fall_speed - 4) * 25)

        for obs in obstacles:
            if obs["y"] < -PLATFORM_H:
                obs["y"] = nejnizsi + mezera
                # nová platforma není moc daleko od té předchozí
                x = nejnizsi_x + random.randint(-250, 250)
                if x < 0:
                    x = 0
                if x > WIDTH - PLATFORM_W:
                    x = WIDTH - PLATFORM_W
                obs["x"] = x
                nejnizsi = obs["y"]
                nejnizsi_x = x
                # s každou platformou trochu zrychlí (max 8)
                if fall_speed < 8:
                    fall_speed += 0.2

        # kolize
        player_rect = pygame.Rect(player_x, player_y, player_size, player_size)
        for obs in obstacles:
            obs_rect = pygame.Rect(obs["x"], obs["y"], obs["w"], obs["h"])
            if player_rect.colliderect(obs_rect):
                # konec hry, uloží se nick a čas do databáze
                seconds = int((pygame.time.get_ticks() - start_ticks) / 1000)
                save_score(nick, seconds)
                current_state = STATE_MENU
                break  # aby se to neulozilo dvakrat

        # vykreslení
        pygame.draw.rect(screen, RED, player_rect)
        for obs in obstacles:
            pygame.draw.rect(screen, BLUE, (obs["x"], obs["y"], obs["w"], obs["h"]))

        # čas a nick nahoře
        cas = int((pygame.time.get_ticks() - start_ticks) / 1000)
        cas_text = font.render(nick + "  Cas: " + str(cas), True, WHITE)
        screen.blit(cas_text, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
