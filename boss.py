import pygame
import math
import random
from settings import BOSS_HP_BASE, BOSS_HP_PER_LEVEL, BOSS_SCORE, RED, MAGENTA


class Boss(pygame.sprite.Sprite):
    def __init__(self, level):
        super().__init__()
        self.level = level
        self.max_hp = BOSS_HP_BASE + BOSS_HP_PER_LEVEL * level
        self.hp = self.max_hp
        self.score = BOSS_SCORE + level * 100
        self.phase = 0
        self.move_timer = 0
        self.target_x = 450
        self.target_y = 120
        self.attack_mode = 0
        self.attack_timer = 0
        self.attack_cooldown = 2500
        self.last_attack = pygame.time.get_ticks()
        self.entering = True

        self.image = self._create_image()
        self.rect = self.image.get_rect(center=(450, -100))
        self.mask = pygame.mask.from_surface(self.image)
        self.alive = True

    def _create_image(self):
        size = 140
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        # Корпус
        body = [
            (size // 2, size - 10),
            (size - 10, size // 2 + 10),
            (size - 20, 20),
            (size // 2, 10),
            (20, 20),
            (10, size // 2 + 10),
        ]
        pygame.draw.polygon(surf, MAGENTA, body)
        pygame.draw.polygon(surf, (80, 0, 80), body, 3)
        # Крылья
        pygame.draw.polygon(surf, RED, [(10, size // 2), (0, size // 2 + 20), (30, size // 2 + 10)])
        pygame.draw.polygon(surf, RED, [(size - 10, size // 2), (size, size // 2 + 20), (size - 30, size // 2 + 10)])
        # Ядро
        pygame.draw.circle(surf, (255, 100, 100), (size // 2, size // 2), 18)
        pygame.draw.circle(surf, (255, 200, 200), (size // 2, size // 2), 10)
        pygame.draw.circle(surf, (255, 255, 255), (size // 2, size // 2), 4)
        # Детали
        for i in range(4):
            angle = math.pi / 4 + i * math.pi / 2
            x = size // 2 + math.cos(angle) * 35
            y = size // 2 + math.sin(angle) * 35
            pygame.draw.circle(surf, (255, 220, 50), (int(x), int(y)), 5)
            pygame.draw.circle(surf, (0, 0, 0), (int(x), int(y)), 5, 1)
        return surf

    def update(self, dt, player_pos, bullet_manager):
        self.phase += dt * 2
        now = pygame.time.get_ticks()

        if self.entering:
            self.rect.y += 1.5 * dt * 60
            if self.rect.centery >= 120:
                self.rect.centery = 120
                self.entering = False
            return

        # Движение
        self.move_timer += dt
        if self.move_timer > 3:
            self.move_timer = 0
            self.target_x = random.randint(150, 750)
            self.target_y = random.randint(80, 200)

        dx = self.target_x - self.rect.centerx
        dy = self.target_y - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist > 2:
            speed = 2.5
            self.rect.x += (dx / dist) * speed * dt * 60
            self.rect.y += (dy / dist) * speed * dt * 60

        # Атаки
        if now - self.last_attack >= self.attack_cooldown:
            self.last_attack = now
            self.attack_mode = (self.attack_mode + 1) % 3
            self._perform_attack(bullet_manager, player_pos)

    def _perform_attack(self, bullet_manager, player_pos):
        cx, cy = self.rect.center
        if self.attack_mode == 0:
            # Круговая атака
            for i in range(12):
                angle = (i / 12) * math.pi * 2
                vx = math.cos(angle) * 4
                vy = math.sin(angle) * 4
                from bullets import Bullet
                bullet_manager.bullets.add(Bullet(cx, cy, vx, vy, 12, RED, 5, friendly=False))
        elif self.attack_mode == 1:
            # Прицельный залп
            bullet_manager.enemy_shoot_spread(cx, cy + 40, count=5, spread=0.2, speed=5, damage=10)
        else:
            # Быстрые снаряды в игрока
            for _ in range(3):
                bullet_manager.enemy_shoot(cx, cy + 40, player_pos[0], player_pos[1], speed=6, damage=10)

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.alive = False
            self.kill()
            return True
        return False

    def draw_hp_bar(self, surface, screen_width):
        bar_w = screen_width - 100
        bar_h = 14
        x = 50
        y = 20
        pygame.draw.rect(surface, (40, 0, 0), (x, y, bar_w, bar_h))
        fill = int(bar_w * max(0, self.hp / self.max_hp))
        pygame.draw.rect(surface, RED, (x, y, fill, bar_h))
        pygame.draw.rect(surface, (255, 255, 255), (x, y, bar_w, bar_h), 2)
        font = pygame.font.SysFont('consolas', 16, bold=True)
        txt = font.render(f"BOSS  {max(0, int(self.hp))}/{self.max_hp}", True, (255, 255, 255))
        surface.blit(txt, (x + 6, y - 1))
