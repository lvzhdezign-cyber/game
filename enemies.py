import pygame
import math
import random
from settings import ENEMY_TYPES, SCREEN_WIDTH


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, etype, speed_mult=1.0):
        super().__init__()
        self.etype = etype
        stats = ENEMY_TYPES[etype]
        self.hp = stats['hp']
        self.max_hp = stats['hp']
        self.speed = stats['speed'] * speed_mult
        self.score = stats['score']
        self.color = stats['color']
        self.shoots = stats['shoots']
        self.shoot_cooldown = random.randint(1500, 3000)
        self.last_shot = pygame.time.get_ticks()
        self.phase = random.uniform(0, math.pi * 2)
        self.pattern = random.choice(['straight', 'sine', 'zigzag'])

        self.image = self._create_image()
        self.rect = self.image.get_rect(center=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.alive = True

    def _create_image(self):
        size = 34
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = self.color
        dark = tuple(max(0, ch - 60) for ch in c)

        if self.etype == 'scout':
            points = [(size // 2, size - 2), (2, 6), (size - 2, 6)]
            pygame.draw.polygon(surf, c, points)
            pygame.draw.polygon(surf, dark, points, 2)
            pygame.draw.circle(surf, (255, 255, 255), (size // 2, size // 2), 3)
        elif self.etype == 'fighter':
            points = [
                (size // 2, size - 2),
                (size - 2, size // 2),
                (size - 6, 4),
                (size // 2, 10),
                (6, 4),
                (2, size // 2),
            ]
            pygame.draw.polygon(surf, c, points)
            pygame.draw.polygon(surf, dark, points, 2)
            pygame.draw.circle(surf, (255, 255, 255), (size // 2, size // 2 + 2), 3)
        elif self.etype == 'tank':
            pygame.draw.rect(surf, c, (4, 4, size - 8, size - 8), border_radius=6)
            pygame.draw.rect(surf, dark, (4, 4, size - 8, size - 8), 2, border_radius=6)
            pygame.draw.rect(surf, (255, 255, 255), (size // 2 - 4, size // 2 - 4, 8, 8))
            pygame.draw.circle(surf, dark, (size // 2, size // 2), 3)
        elif self.etype == 'kamikaze':
            points = [
                (size // 2, size - 2),
                (size - 2, size // 2 + 4),
                (size // 2, 2),
                (2, size // 2 + 4),
            ]
            pygame.draw.polygon(surf, c, points)
            pygame.draw.polygon(surf, dark, points, 2)
            pygame.draw.circle(surf, (255, 255, 100), (size // 2, size // 2), 4)
        elif self.etype == 'sniper':
            pygame.draw.polygon(surf, c, [
                (size // 2, size - 2),
                (size - 4, size // 2),
                (size // 2, 2),
                (4, size // 2),
            ])
            pygame.draw.polygon(surf, dark, [
                (size // 2, size - 2),
                (size - 4, size // 2),
                (size // 2, 2),
                (4, size // 2),
            ], 2)
            pygame.draw.line(surf, (255, 255, 255), (size // 2, size // 2), (size // 2, size - 4), 2)
        return surf

    def update(self, dt, player_pos, screen_height):
        self.phase += dt * 2
        if self.pattern == 'straight':
            self.rect.y += self.speed * dt * 60
        elif self.pattern == 'sine':
            self.rect.y += self.speed * dt * 60
            self.rect.x += math.sin(self.phase) * 1.5
        elif self.pattern == 'zigzag':
            self.rect.y += self.speed * dt * 60
            if math.sin(self.phase) > 0:
                self.rect.x += self.speed * 0.8 * dt * 60
            else:
                self.rect.x -= self.speed * 0.8 * dt * 60

        # Не даем выйти за боковые границы
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH

        if self.rect.top > screen_height + 40:
            self.alive = False
            self.kill()

    def try_shoot(self, bullet_manager, player_pos):
        if not self.shoots:
            return False
        now = pygame.time.get_ticks()
        if now - self.last_shot < self.shoot_cooldown:
            return False
        self.last_shot = now
        if self.etype == 'sniper':
            bullet_manager.enemy_shoot(
                self.rect.centerx, self.rect.centery,
                player_pos[0], player_pos[1],
                speed=6, damage=15
            )
        elif self.etype == 'tank':
            bullet_manager.enemy_shoot_spread(
                self.rect.centerx, self.rect.centery,
                count=3, spread=0.35, speed=4, damage=8
            )
        else:
            bullet_manager.enemy_shoot(
                self.rect.centerx, self.rect.centery,
                player_pos[0], player_pos[1],
                speed=4, damage=10
            )
        return True

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.alive = False
            self.kill()
            return True
        return False

    def draw_hp_bar(self, surface):
        if self.hp >= self.max_hp:
            return
        w = self.rect.width
        h = 3
        x = self.rect.x
        y = self.rect.y - 6
        pygame.draw.rect(surface, (60, 0, 0), (x, y, w, h))
        fill = int(w * (self.hp / self.max_hp))
        pygame.draw.rect(surface, (0, 200, 0), (x, y, fill, h))
