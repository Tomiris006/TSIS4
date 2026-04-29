import pygame
import random
import json
from db import *

pygame.init()

WIDTH, HEIGHT = 600, 600
CELL = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake TSIS4")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)

# -------- SETTINGS --------
def load_settings():
    try:
        return json.load(open("settings.json"))
    except:
        return {"snake_color":[0,255,0],"grid":True}

settings = load_settings()

# -------- USER --------
username = input("Enter username: ")
init_db()
player_id = get_or_create_player(username)
best_score = get_personal_best(player_id)

# -------- GAME INIT --------
snake = [(300,300)]
direction = (CELL, 0)

food = None
poison = None

score = 0
level = 1
base_speed = 7
speed = base_speed

# POWER-UPS
power_up = None
active_power = None
power_timer = 0

# -------- SPAWN --------
def spawn_food():
    return (random.randrange(0, WIDTH, CELL),
            random.randrange(0, HEIGHT, CELL))

def spawn_poison():
    return (random.randrange(0, WIDTH, CELL),
            random.randrange(0, HEIGHT, CELL))

def spawn_power():
    types = ["speed", "slow", "shield"]
    return {
        "pos": (random.randrange(0, WIDTH, CELL),
                random.randrange(0, HEIGHT, CELL)),
        "type": random.choice(types),
        "spawn_time": pygame.time.get_ticks()
    }

food = spawn_food()

# -------- GAME LOOP --------
running = True
game_over = False

while running:

    clock.tick(speed)
    current_time = pygame.time.get_ticks()

    # EVENTS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and direction != (0, CELL):
                direction = (0, -CELL)
            elif event.key == pygame.K_DOWN and direction != (0, -CELL):
                direction = (0, CELL)
            elif event.key == pygame.K_LEFT and direction != (CELL, 0):
                direction = (-CELL, 0)
            elif event.key == pygame.K_RIGHT and direction != (-CELL, 0):
                direction = (CELL, 0)

    if not game_over:

        # -------- SPAWN POWER-UP --------
        if power_up is None and random.randint(1, 200) == 1:
            power_up = spawn_power()

        if power_up and current_time - power_up["spawn_time"] > 8000:
            power_up = None

        # -------- MOVE --------
        head = snake[0]
        new_head = (head[0] + direction[0], head[1] + direction[1])
        snake.insert(0, new_head)

        # -------- WALL COLLISION --------
        if (
            new_head[0] < 0 or new_head[0] >= WIDTH or
            new_head[1] < 0 or new_head[1] >= HEIGHT
        ):
            if active_power == "shield":
                active_power = None
            else:
                game_over = True

        # -------- SELF COLLISION --------
        if new_head in snake[1:]:
            if active_power == "shield":
                active_power = None
            else:
                game_over = True

        # -------- FOOD --------
        if new_head == food:
            score += 10
            food = spawn_food()

            if random.randint(1,4) == 1:
                poison = spawn_poison()
        else:
            snake.pop()

        # -------- POISON --------
        if poison and new_head == poison:
            poison = None
            for _ in range(2):
                if len(snake) > 1:
                    snake.pop()
            if len(snake) <= 1:
                game_over = True

        # -------- POWER-UP COLLECT --------
        if power_up and new_head == power_up["pos"]:
            active_power = power_up["type"]
            power_timer = current_time
            power_up = None

        # -------- POWER EFFECT --------
        speed = base_speed + level

        if active_power == "speed":
            speed = base_speed + level + 5
        elif active_power == "slow":
            speed = max(5, base_speed - 2)

        if active_power and current_time - power_timer > 5000:
            active_power = None

        # -------- LEVEL --------
        if score > 0 and score % 50 == 0:
            level += 1

    # -------- DRAW --------
    screen.fill((0,0,0))

    if settings.get("grid"):
        for x in range(0, WIDTH, CELL):
            pygame.draw.line(screen, (40,40,40), (x,0), (x,HEIGHT))
        for y in range(0, HEIGHT, CELL):
            pygame.draw.line(screen, (40,40,40), (0,y), (WIDTH,y))

    # SNAKE
    for s in snake:
        pygame.draw.rect(screen, settings["snake_color"], (*s, CELL, CELL))

    # FOOD
    pygame.draw.rect(screen, (0,255,0), (*food, CELL, CELL))

    # POISON
    if poison:
        pygame.draw.rect(screen, (150,0,0), (*poison, CELL, CELL))

    # POWER-UP
    if power_up:
        color = (0,0,255)
        if power_up["type"] == "shield":
            color = (255,255,0)
        elif power_up["type"] == "slow":
            color = (0,255,255)

        pygame.draw.rect(screen, color, (*power_up["pos"], CELL, CELL))

    # UI
    screen.blit(font.render(f"Score: {score}", True, (255,255,255)), (10,10))
    screen.blit(font.render(f"Level: {level}", True, (255,255,255)), (10,40))
    screen.blit(font.render(f"Best: {best_score}", True, (255,255,255)), (10,70))

    if active_power:
        screen.blit(font.render(f"Power: {active_power}", True, (255,255,0)), (10,100))

    if game_over:
        screen.blit(font.render("GAME OVER", True, (255,0,0)), (220,250))
        screen.blit(font.render("Press R to Restart", True, (255,255,255)), (180,300))

        keys = pygame.key.get_pressed()
        if keys[pygame.K_r]:
            save_game(player_id, score, level)
            snake = [(300,300)]
            score = 0
            level = 1
            direction = (CELL,0)
            food = spawn_food()
            poison = None
            active_power = None
            game_over = False

    pygame.display.flip()

# SAVE RESULT
save_game(player_id, score, level)

pygame.quit()