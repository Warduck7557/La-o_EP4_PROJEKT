import random

# Část 2: Proměnné, stavy a překážky
STATE_MENU = 0
STATE_GAME = 1
STATE_SCORE = 2
current_state = STATE_MENU

player_x = WIDTH // 2
player_y = 50
player_size = 30
player_speed = 6
fall_speed = 4

level = 1  # aktuální level

# překážky na začátku hry
obstacles = [
    {"x": 100, "y": 200, "w": 400, "h": 20},
    {"x": 50, "y": 400, "w": 350, "h": 20},
    {"x": 150, "y": 600, "w": 350, "h": 20},
]


def reset_game():
    # vrátí hru úplně na začátek (od prvního levelu)
    global player_x, player_y, level, fall_speed, obstacles
    player_x = WIDTH // 2
    player_y = 50
    level = 1
    fall_speed = 4
    obstacles = [
        {"x": 100, "y": 200, "w": 400, "h": 20},
        {"x": 50, "y": 400, "w": 350, "h": 20},
        {"x": 150, "y": 600, "w": 350, "h": 20},
    ]


def dalsi_level():
    # hráč spadl na konec obrazovky, jdeme na další level
    global player_x, player_y, level, fall_speed, obstacles
    level += 1
    player_x = WIDTH // 2
    player_y = 50

    # každý level padá o trochu rychleji (max 10 aby to šlo hrát)
    if fall_speed < 10:
        fall_speed += 1

    # nové překážky na náhodných místech
    obstacles = []
    for i in range(3):
        sirka = random.randint(250, 400)
        x = random.randint(0, WIDTH - sirka)
        y = 200 + i * 200
        obstacles.append({"x": x, "y": y, "w": sirka, "h": 20})


def kontrola_dna():
    # zavolat v herní smyčce, když je stav STATE_GAME
    if player_y > HEIGHT:
        dalsi_level()


running = True
start_ticks = 0
