import pygame
import math
from settings import BULLET_SPEED, ENEMY_BULLET_SPEED, CYAN, RED, YELLOW


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, vx, vy, damage=1, color=CYAN, size=4, friendly=True):
        super().__init__()
        self.image = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (size, size), size)
        pygame.draw.circle(self.image, (255, 255, 255), (size, size), max(1, size // 2))
        self.rect = self.image.get_rect(center=(x, y))
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.friendly = friendly
        self.alive = True

    def update(self, dt):
        self.rect.x += self.vx * dt * 60
        self.rect.y += self.vy * dt * 60
        if (self.rect.bottom < -20 or self.rect.top > 700 or
                self.rect.right < -20 or self.rect.left > 950):
            self.alive = False
            self.kill()


class BulletManager:
    def __init__(self):
        self.bullets = pygame.sprite.Group()

    def player_shoot(self, x, y, weapon_level=1):
        if weapon_level == 1:
            self.bullets.add(Bullet(x, y, 0, -BULLET_SPEED, 1, CYAN, 4))
        elif weapon_level == 2:
            self.bullets.add(Bullet(x - 8, y, 0, -BULLET_SPEED, 1, CYAN, 4))
            self.bullets.add(Bullet(x + 8, y, 0, -BULLET_SPEED, 1, CYAN, 4))
        elif weapon_level == 3:
            self.bullets.add(Bullet(x, y, 0, -BULLET_SPEED, 1, CYAN, 4))
            self.bullets.add(Bullet(x - 10, y, -1.5, -BULLET_SPEED, 1, CYAN, 4))
            self.bullets.add(Bullet(x + 10, y, 1.5, -BULLET_SPEED, 1, CYAN, 4))
        elif weapon_level >= 4:
            self.bullets.add(Bullet(x, y, 0, -BULLET_SPEED * 1.2, 2, YELLOW, 5))
            self.bullets.add(Bullet(x - 10, y, -1.5, -BULLET_SPEED, 1, CYAN, 4))
            self.bullets.add(Bullet(x + 10, y, 1.5, -BULLET_SPEED, 1, CYAN, 4))
            self.bullets.add(Bullet(x - 18, y, -3.0, -BULLET_SPEED * 0.9, 1, CYAN, 4))
            self.bullets.add(Bullet(x + 18, y, 3.0, -BULLET_SPEED * 0.9, 1, CYAN, 4))

    def enemy_shoot(self, x, y, target_x, target_y, speed=ENEMY_BULLET_SPEED, damage=10):
        angle = math.atan2(target_y - y, target_x - x)
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed
        self.bullets.add(Bullet(x, y, vx, vy, damage, RED, 4, friendly=False))

    def enemy_shoot_spread(self, x, y, count=3, spread=0.4, speed=ENEMY_BULLET_SPEED, damage=8):
        base_angle = math.pi / 2
        for i in range(count):
            offset = (i - (count - 1) / 2) * spread
            angle = base_angle + offset
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.bullets.add(Bullet(x, y, vx, vy, damage, RED, 4, friendly=False))

    def update(self, dt):
        self.bullets.update(dt)

    def draw(self, surface):
        self.bullets.draw(surface)

    def clear(self):
        for b in self.bullets[:]:
            b.kill()
        self.bullets.empty()
