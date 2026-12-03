import pygame
import math
import random
from settings import POWERUP_SPEED, POWERUP_LIFETIME, POWERUP_TYPES, SCREEN_HEIGHT


class PowerUp(pygame.sprite.Sprite):
    COLORS = {
        'heal':   (50, 220, 80),
        'shield': (80, 180, 255),
        'rapid':  (255, 220, 50),
        'spread': (255, 150, 50),
        'bomb':   (220, 50, 220),
    }
    ICONS = {
        'heal':   '+',
        'shield': 'S',
        'rapid':  'R',
        'spread': 'W',
        'bomb':   'B',
    }

    def __init__(self, x, y, ptype=None):
        super().__init__()
        self.ptype = ptype or random.choice(POWERUP_TYPES)
        self.color = self.COLORS[self.ptype]
        self.spawn_time = pygame.time.get_ticks()
        self.phase = 0

        self.image = pygame.Surface((28, 28), pygame.SRCALPHA)
        self._redraw()
        self.rect = self.image.get_rect(center=(x, y))
        self.alive = True

    def _redraw(self):
        self.image.fill((0, 0, 0, 0))
        pygame.draw.circle(self.image, self.color, (14, 14), 12)
        pygame.draw.circle(self.image, (255, 255, 255), (14, 14), 12, 2)
        font = pygame.font.SysFont('consolas', 16, bold=True)
        txt = font.render(self.ICONS[self.ptype], True, (255, 255, 255))
        r = txt.get_rect(center=(14, 15))
        self.image.blit(txt, r)

    def update(self, dt):
        self.phase += dt * 4
        self.rect.y += POWERUP_SPEED * dt * 60
        self.rect.x += math.sin(self.phase) * 0.8

        now = pygame.time.get_ticks()
        if now - self.spawn_time > POWERUP_LIFETIME:
            self.alive = False
            self.kill()
        elif self.rect.top > SCREEN_HEIGHT + 20:
            self.alive = False
            self.kill()

    def apply(self, player, bomb_callback=None):
        if self.ptype == 'heal':
            player.heal(30)
        elif self.ptype == 'shield':
            player.add_shield(50)
        elif self.ptype == 'rapid':
            player.rapid_fire_timer = max(player.rapid_fire_timer, 8000)
        elif self.ptype == 'spread':
            player.spread_timer = max(player.spread_timer, 8000)
        elif self.ptype == 'bomb':
            if bomb_callback:
                bomb_callback()
