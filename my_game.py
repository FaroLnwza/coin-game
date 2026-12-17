import math
import os
import random
import pygame
import pgzrun

pygame.init()
_info = pygame.display.Info()
_scr_w = _info.current_w if _info.current_w > 0 else 1280
_scr_h = _info.current_h if _info.current_h > 0 else 720

WIDTH = max(800, min(1280, int(_scr_w * 0.85)))
HEIGHT = max(500, min(760, int(_scr_h * 0.82)))

_pos_x = max(0, (_scr_w - WIDTH) // 2)
_pos_y = max(20, (_scr_h - HEIGHT) // 2 - 15)
os.environ["SDL_VIDEO_WINDOW_POS"] = f"{_pos_x},{_pos_y}"

player = Actor("alien", (WIDTH // 2, HEIGHT - 65))
coins = Actor("coins", (WIDTH // 2, 60))

score = 0
best_score = 0
lives = 5
game_over = False
paused = False
prev_pause_pressed = False
coin_type = "normal"  # "normal", "bonus", "bomb"
move_mode = "straight"  # "straight", "zigzag"
fall_speed = 2.0
player_speed = 11
tick = 0
base_x = WIDTH // 2
drift_amp = 0
drift_freq = 0.06


def get_level():
    return 1 + (score // 5)


def apply_coin_sprite():
    if coin_type == "bomb":
        coins.image = "bomb"
    elif coin_type == "bonus":
        coins.image = "bonus"
    else:
        coins.image = "coins"


def reset_coin():
    global coin_type, move_mode, base_x, drift_amp, drift_freq
    lvl = get_level()

    spread = min(WIDTH - 160, max(220, int(WIDTH * 0.42)) + (lvl - 1) * 55)
    min_x = max(60, int(player.x - spread))
    max_x = min(WIDTH - 60, int(player.x + spread))
    base_x = random.randint(min_x, max_x)
    coins.x = base_x
    coins.y = 60

    zigzag_chance = 0.15 if lvl == 1 else min(0.75, 0.25 + (lvl - 1) * 0.10)
    if random.random() < zigzag_chance:
        move_mode = "zigzag"
        drift_amp = random.randint(45, min(130, 55 + lvl * 15))
        drift_freq = random.uniform(0.055, min(0.15, 0.075 + lvl * 0.012))
    else:
        move_mode = "straight"
        drift_amp = 0
        drift_freq = 0.06

    bomb_chance = min(0.42, 0.14 + (lvl - 1) * 0.05)
    bonus_chance = max(0.12, 0.24 - (lvl - 1) * 0.02)

    roll = random.random()
    if roll < bomb_chance:
        coin_type = "bomb"
    elif roll < bomb_chance + bonus_chance:
        coin_type = "bonus"
    else:
        coin_type = "normal"
    apply_coin_sprite()


def get_player_hitbox():
    return Rect(player.x - 26, player.y - 38, 52, 76)


def get_coin_hitbox():
    return Rect(coins.x - 24, coins.y - 24, 48, 48)


def restart_game():
    global score, lives, game_over, paused, fall_speed, tick
    score = 0
    lives = 5
    fall_speed = 2.0
    tick = 0
    game_over = False
    paused = False
    player.pos = (WIDTH // 2, HEIGHT - 65)
    reset_coin()


def update_best():
    global best_score
    if score > best_score:
        best_score = score


def draw():
    screen.clear()
    lvl = get_level()
    if not game_over:
        screen.draw.text(f"Score: {score}", (20, 14), color="white", fontsize=36)
        screen.draw.text(
            f"Level: {lvl}", (20, 54), color="orange", fontsize=32
        )
        screen.draw.text(
            f"Best: {best_score}", (20, 92), color="gold", fontsize=30
        )
        screen.draw.text(
            f"Speed: {fall_speed:.1f}", (20, 128), color="cyan", fontsize=26
        )
        screen.draw.text(
            f"Lives: {lives}", (WIDTH - 190, 14), color="white", fontsize=36
        )
        screen.draw.text(
            f"Item: {coin_type.upper()}",
            (WIDTH - 230, 54),
            color="yellow",
            fontsize=28,
        )
        screen.draw.text(
            f"Move: {move_mode.upper()}",
            (WIDTH - 230, 90),
            color="lightgreen" if move_mode == "straight" else "violet",
            fontsize=26,
        )
        screen.draw.text(
            "P / Esc: Pause", (20, HEIGHT - 38), color="lightgray", fontsize=24
        )

        player.draw()
        coins.draw()

        if paused:
            screen.draw.text(
                "PAUSED",
                (WIDTH // 2 - 175, HEIGHT // 2 - 90),
                color="cyan",
                fontsize=110,
            )
            screen.draw.text(
                "Press P or Esc to Resume",
                (WIDTH // 2 - 185, HEIGHT // 2 + 25),
                color="white",
                fontsize=34,
            )
    else:
        screen.draw.text(
            "Game Over",
            (WIDTH // 2 - 275, int(HEIGHT * 0.18)),
            color="white",
            fontsize=125,
        )
        screen.draw.text(
            f"Score: {score}  (Lv.{lvl})",
            (WIDTH // 2 - 175, int(HEIGHT * 0.40)),
            color="yellow",
            fontsize=42,
        )
        screen.draw.text(
            f"Best Score: {best_score}",
            (WIDTH // 2 - 175, int(HEIGHT * 0.48)),
            color="gold",
            fontsize=42,
        )
        screen.draw.text(
            "Press R to Restart",
            (WIDTH // 2 - 155, int(HEIGHT * 0.58)),
            color="cyan",
            fontsize=36,
        )


def update():
    global game_over, score, lives, fall_speed, paused, prev_pause_pressed, tick

    if game_over:
        if keyboard.r:
            restart_game()
        return

    pause_pressed = bool(keyboard.p or keyboard.escape)
    if pause_pressed and not prev_pause_pressed:
        paused = not paused
    prev_pause_pressed = pause_pressed

    if paused:
        return

    if lives > 0:
        tick += 1
        lvl = get_level()

        if keyboard.left or keyboard.a:
            player.x -= player_speed
            player.flip_x = True
        elif keyboard.right or keyboard.d:
            player.x += player_speed
            player.flip_x = False

        if player.x < 30:
            player.x = 30
        if player.x > WIDTH - 30:
            player.x = WIDTH - 30

        fall_speed = min(12.5, 2.0 + (lvl - 1) * 1.2 + (score % 5) * 0.16)
        coins.y += fall_speed
        if move_mode == "zigzag" and drift_amp > 0:
            new_x = base_x + math.sin(tick * drift_freq) * drift_amp
            coins.x = max(55, min(WIDTH - 55, new_x))

        p_box = get_player_hitbox()
        c_box = get_coin_hitbox()

        if p_box.colliderect(c_box):
            if coin_type == "bomb":
                dmg = 2 if lvl >= 4 else 1
                lives -= dmg
                sounds.misscoin.play()
            elif coin_type == "bonus":
                score += 2
                update_best()
                sounds.getcoin.play()
            else:
                score += 1
                update_best()
                sounds.getcoin.play()
            reset_coin()
            return

        if coins.y > HEIGHT:
            if coin_type != "bomb":
                lives -= 1
                sounds.misscoin.play()
            reset_coin()

    if lives <= 0 and not game_over:
        lives = 0
        update_best()
        game_over = True
        sounds.gameover.play()


pgzrun.go()