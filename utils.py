import pygame
import math
import random
import json
import os


def load_highscore(path='highscore.json'):
    try:
        if os.path.exists(path):
            with open(path, 'r') as f:
                return int(json.load(f).get('score', 0))
    except Exception:
        pass
    return 0


def save_highscore(score, path='highscore.json'):
    try:
        with open(path, 'w') as f:
            json.dump({'score': int(score)}, f)
    except Exception:
        pass


def angle_between(p1, p2):
    return math.atan2(p2[1] - p1[1], p2[0] - p1[0])


def distance(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def clamp(value, min_v, max_v):
    return max(min_v, min(value, max_v))


def random_color():
    return (random.randint(80, 255), random.randint(80, 255), random.randint(80, 255))


def draw_text(surface, text, x, y, font, color=(255, 255, 255), center=False, shadow=True):
    if shadow:
        shadow_surf = font.render(text, True, (0, 0, 0))
        shadow_rect = shadow_surf.get_rect()
        if center:
            shadow_rect.center = (x + 2, y + 2)
        else:
            shadow_rect.topleft = (x + 2, y + 2)
        surface.blit(shadow_surf, shadow_rect)
    txt_surf = font.render(text, True, color)
    rect = txt_surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(txt_surf, rect)
    return rect


def draw_text_outline(surface, text, x, y, font, color, outline_color=(0, 0, 0), center=False):
    txt_surf = font.render(text, True, color)
    rect = txt_surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            if dx == 0 and dy == 0:
                continue
            out = font.render(text, True, outline_color)
            surface.blit(out, (rect.x + dx, rect.y + dy))
    surface.blit(txt_surf, rect)
    return rect


def create_starfield(width, height, count):
    stars = []
    for _ in range(count):
        stars.append({
            'x': random.randint(0, width),
            'y': random.randint(0, height),
            'size': random.uniform(0.5, 2.5),
            'speed': random.uniform(0.3, 2.0),
            'brightness': random.randint(100, 255),
        })
    return stars


def update_starfield(stars, width, height):
    for s in stars:
        s['y'] += s['speed']
        if s['y'] > height:
            s['y'] = 0
            s['x'] = random.randint(0, width)


def draw_starfield(surface, stars):
    for s in stars:
        c = s['brightness']
        pygame.draw.circle(surface, (c, c, c), (int(s['x']), int(s['y'])), s['size'])
