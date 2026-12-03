import pygame
import math
from settings import (
    PLAYER_SPEED, PLAYER_SHOOT_COOLDOWN, PLAYER_MAX_HP,
    PLAYER_INVINCIBLE_TIME, SCREEN_WIDTH, SCREEN_HEIGHT,
    CYAN, WHITE, BLUE
)
from utils import clamp


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.base_image = self._create_image()
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(x, y))
        self.mask = pygame.mask.from_surface(self.image)

        self.hp = PLAYER_MAX_HP
        self.max_hp = PLAYER_MAX_HP
        self.weapon_level = 1
        self.shield = 0
        self.max_shield = 50
        self.rapid_fire_timer = 0
        self.spread_timer = 0
        self.invincible_timer = 0
        self.last_shot_time = 0
        self.lives = 3
        self.thruster_phase = 0

    def _create_image(self):
        size = 40
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        # Корпус
        points = [
            (size // 2, 2),
            (size - 4, size - 6),
            (size // 2, size - 12),
            (4, size - 6),
        ]
        pygame.draw.polygon(surf, BLUE, points)
        pygame.draw.polygon(surf, CYAN, points, 2)
        # Кабина
        pygame.draw.circle(surf, WHITE, (size // 2, size // 2 - 2), 4)
        pygame.draw.circle(surf, CYAN, (size // 2, size // 2 - 2), 2)
        # Крылья-детали
        pygame.draw.line(surf, CYAN, (6, size - 8), (14, size - 14), 2)
        pygame.draw.line(surf, CYAN, (size - 6, size - 8), (size - 14, size - 14), 2)
        return surf

    def take_damage(self, amount):
        if self.invincible_timer > 0:
            return False
        if self.shield > 0:
            absorbed = min(self.shield, amount)
            self.shield -= absorbed
            amount -= absorbed
        if amount > 0:
            self.hp -= amount
        self.invincible_timer = PLAYER_INVINCIBLE_TIME
        return self.hp <= 0

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def add_shield(self, amount):
        self.shield = min(self.max_shield, self.shield + amount)

    def upgrade_weapon(self):
        self.weapon_level = min(4, self.weapon_level + 1)

    def update(self, dt, keys, screen_rect):
        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += PLAYER_SPEED
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= PLAYER_SPEED
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += PLAYER_SPEED

        # Диагонали — нормализация
        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        self.rect.x += dx * dt * 60
        self.rect.y += dy * dt * 60
        self.rect.clamp_ip(screen_rect)

        # Таймеры
        if self.invincible_timer > 0:
            self.invincible_timer -= dt * 1000
        if self.rapid_fire_timer > 0:
            self.rapid_fire_timer -= dt * 1000
        if self.spread_timer > 0:
            self.spread_timer -= dt * 1000

        self.thruster_phase += dt * 15

        # Мерцание при неуязвимости
        if self.invincible_timer > 0:
            if int(self.invincible_timer // 80) % 2 == 0:
                self.image = self.base_image.copy()
                self.image.set_alpha(80)
            else:
                self.image = self.base_image.copy()
        else:
            self.image = self.base_image.copy()

    def can_shoot(self, current_time):
        cooldown = PLAYER_SHOOT_COOLDOWN
        if self.rapid_fire_timer > 0:
            cooldown //= 2
        return current_time - self.last_shot_time >= cooldown

    def shoot(self, bullet_manager, current_time):
        if not self.can_shoot(current_time):
            return False
        self.last_shot_time = current_time
        level = self.weapon_level
        if self.spread_timer > 0:
            level = min(4, level + 1)
        bullet_manager.player_shoot(self.rect.centerx, self.rect.top + 4, level)
        return True

    def draw_thruster(self, surface):
        if self.invincible_timer > 0 and int(self.invincible_timer // 80) % 2 == 0:
            return
        cx = self.rect.centerx
        bottom = self.rect.bottom - 8
        flicker = math.sin(self.thruster_phase) * 3
        flame_len = 8 + flicker
        points = [
            (cx - 4, bottom),
            (cx, bottom + flame_len),
            (cx + 4, bottom),
        ]
        pygame.draw.polygon(surface, (255, 200, 50), points)
        inner = [
            (cx - 2, bottom),
            (cx, bottom + flame_len * 0.6),
            (cx + 2, bottom),
        ]
        pygame.draw.polygon(surface, (255, 255, 200), inner)

    def draw_shield(self, surface):
        if self.shield <= 0:
            return
        cx, cy = self.rect.center
        radius = 28
        alpha = int(80 + 60 * (self.shield / self.max_shield))
        shield_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(shield_surf, (80, 180, 255, alpha), (radius, radius), radius, 2)
        pygame.draw.circle(shield_surf, (150, 220, 255, alpha // 2), (radius, radius), radius - 2, 1)
        surface.blit(shield_surf, (cx - radius, cy - radius))

    def draw(self, surface):
        self.draw_thruster(surface)
        surface.blit(self.image, self.rect)
        self.draw_shield(surface)
