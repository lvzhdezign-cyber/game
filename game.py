import pygame
import random
import math
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    BLACK, ENEMY_TYPES, ENEMY_SPAWN_INTERVAL,
    BOSS_WAVE_INTERVAL, POWERUP_CHANCE, LEVELS,
)
from player import Player
from enemies import Enemy
from boss import Boss
from bullets import BulletManager
from powerups import PowerUp
from particles import ParticleSystem
from ui import UI
from utils import (
    create_starfield, update_starfield, draw_starfield,
    load_highscore, save_highscore, distance
)


class Game:
    STATE_MENU = 'menu'
    STATE_PLAYING = 'playing'
    STATE_PAUSED = 'paused'
    STATE_GAME_OVER = 'game_over'

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        self.ui = UI()
        self.stars = create_starfield(SCREEN_WIDTH, SCREEN_HEIGHT, 150)
        self.highscore = load_highscore()

        self.reset_game()
        self.state = self.STATE_MENU

    def reset_game(self):
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80)
        self.enemies = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.boss = None
        self.bullets = BulletManager()
        self.particles = ParticleSystem()
        self.score = 0
        self.wave = 1
        self.wave_timer = 0
        self.spawn_timer = 0
        self.enemies_to_spawn_in_wave = 0
        self.wave_announce_timer = 0
        self.wave_announce_text = ""
        self.new_record = False
        self.bombs = 1
        self.screen_rect = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        self._start_wave()

    def _get_level_settings(self):
        idx = min(len(LEVELS) - 1, self.wave - 1)
        return LEVELS[idx]

    def _start_wave(self):
        lvl = self._get_level_settings()
        self.enemies_to_spawn_in_wave = lvl['max_enemies']
        self.spawn_timer = 0
        self.wave_announce_timer = 2000
        is_boss_wave = (self.wave % BOSS_WAVE_INTERVAL == 0)
        self.wave_announce_text = "BOSS!" if is_boss_wave else f"WAVE {self.wave}"
        self.ui.notify(self.wave_announce_text, (255, 80, 80) if is_boss_wave else (80, 220, 220))
        if is_boss_wave:
            self.boss = Boss(self.wave)

    def _spawn_enemy(self):
        lvl = self._get_level_settings()
        if self.enemies_to_spawn_in_wave <= 0:
            return
        if len(self.enemies) >= lvl['max_enemies']:
            return
        # Выбор типа врага в зависимости от волны
        weights = {
            'scout': 5,
            'fighter': 2 + self.wave // 2,
            'kamikaze': 1 + self.wave // 3,
            'tank': max(0, self.wave - 2),
            'sniper': max(0, self.wave - 3),
        }
        types = list(weights.keys())
        w = [weights[t] for t in types]
        etype = random.choices(types, weights=w, k=1)[0]

        x = random.randint(40, SCREEN_WIDTH - 40)
        y = -30
        enemy = Enemy(x, y, etype, speed_mult=lvl['enemy_speed_mult'])
        self.enemies.add(enemy)
        self.enemies_to_spawn_in_wave -= 1

    def _use_bomb(self):
        if self.bombs <= 0:
            return
        self.bombs -= 1
        self.ui.notify("BOMB!", (255, 100, 255))
        # Уничтожить всех врагов на экране
        for e in self.enemies[:]:
            self.particles.emit_explosion(e.rect.centerx, e.rect.centery, e.color, 20, 4)
            self.score += e.score
            e.kill()
        # Уничтожить вражеские пули
        for b in self.bullets.bullets[:]:
            if not b.friendly:
                b.kill()
        # Урон боссу
        if self.boss and self.boss.alive:
            self.boss.take_damage(25)
            self.particles.emit_explosion(self.boss.rect.centerx, self.boss.rect.centery, (255, 100, 255), 40, 6)
        # Большая вспышка
        self.particles.emit_explosion(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, (255, 200, 255), 80, 10)

    def _check_wave_complete(self):
        if self.wave_announce_timer > 0:
            return
        if self.enemies_to_spawn_in_wave > 0:
            return
        if len(self.enemies) > 0:
            return
        if self.boss and self.boss.alive:
            return
        # Волна завершена
        self.wave += 1
        if self.wave > 1 and (self.wave - 1) % 3 == 0:
            self.bombs = min(3, self.bombs + 1)
            self.ui.notify("+1 BOMB", (255, 100, 255))
        self._start_wave()

    def _handle_collisions(self):
        player = self.player
        player_rect = self.rect = player.rect

        # Пули игрока vs враги
        for bullet in self.bullets.bullets[:]:
            if not bullet.friendly:
                continue
            hit = False
            for e in self.enemies[:]:
                if pygame.sprite.collide_mask(bullet, e):
                    killed = e.take_damage(bullet.damage)
                    self.particles.emit_spark(bullet.rect.centerx, bullet.rect.centery, e.color, 6, 2)
                    if killed:
                        self.particles.emit_explosion(e.rect.centerx, e.rect.centery, e.color, 25, 5)
                        self.score += e.score
                        if random.random() < POWERUP_CHANCE:
                            self.powerups.add(PowerUp(e.rect.centerx, e.rect.centery))
                    bullet.kill()
                    hit = True
                    break
            if hit:
                continue
            # Пули vs босс
            if self.boss and self.boss.alive:
                if pygame.sprite.collide_mask(bullet, self.boss):
                    killed = self.boss.take_damage(bullet.damage)
                    self.particles.emit_spark(bullet.rect.centerx, bullet.rect.centery, (255, 200, 200), 4, 2)
                    if killed:
                        self.particles.emit_explosion(self.boss.rect.centerx, self.boss.rect.centery,
                                                      (255, 100, 200), 80, 10)
                        self.score += self.boss.score
                        self.ui.notify("BOSS DEFEATED!", (255, 220, 50), 2500)
                        self.boss = None
                        # Дроп с босса
                        for ptype in ['heal', 'shield', 'spread']:
                            self.powerups.add(PowerUp(self.boss.rect.centerx if self.boss else SCREEN_WIDTH // 2,
                                                     150, ptype))
                    bullet.kill()

        # Вражеские пули vs игрок
        for bullet in self.bullets.bullets[:]:
            if bullet.friendly:
                continue
            if bullet.rect.colliderect(player_rect):
                dead = player.take_damage(bullet.damage)
                self.particles.emit_spark(bullet.rect.centerx, bullet.rect.centery, (255, 100, 100), 8, 3)
                bullet.kill()
                if dead:
                    self._player_died()
                    return

        # Враги vs игрок (столкновение)
        for e in self.enemies[:]:
            if pygame.sprite.collide_mask(player, e):
                if e.etype == 'kamikaze':
                    self.particles.emit_explosion(e.rect.centerx, e.rect.centery, e.color, 30, 5)
                    e.kill()
                dead = player.take_damage(25)
                self.particles.emit_spark(player.rect.centerx, player.rect.centery, (255, 200, 100), 10, 4)
                if dead:
                    self._player_died()
                    return

        # Босс vs игрок
        if self.boss and self.boss.alive and pygame.sprite.collide_mask(player, self.boss):
            dead = player.take_damage(40)
            if dead:
                self._player_died()
                return

        # Бонусы vs игрок
        for p in self.powerups[:]:
            if p.rect.colliderect(player_rect):
                p.apply(player, bomb_callback=self._use_bomb)
                self.particles.emit_explosion(p.rect.centerx, p.rect.centery, p.color, 15, 3)
                self.ui.notify(f"+ {p.ptype.upper()}", p.color, 1000)
                p.kill()

    def _player_died(self):
        self.particles.emit_explosion(self.player.rect.centerx, self.player.rect.centery,
                                      (100, 180, 255), 60, 8)
        self.player.lives -= 1
        if self.player.lives <= 0:
            self._game_over()
        else:
            # Респаун
            self.player.hp = self.player.max_hp
            self.player.shield = 0
            self.player.invincible_timer = 2500
            self.player.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80)
            self.bullets.clear()
            self.ui.notify(f"LIVES: {self.player.lives}", (255, 100, 100), 1500)

    def _game_over(self):
        self.new_record = self.score > self.highscore
        if self.new_record:
            self.highscore = self.score
            save_highscore(self.highscore)
        self.state = self.STATE_GAME_OVER

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == self.STATE_PLAYING:
                        self.state = self.STATE_PAUSED
                    elif self.state == self.STATE_PAUSED:
                        self.state = self.STATE_PLAYING
                    elif self.state == self.STATE_GAME_OVER:
                        self.state = self.STATE_MENU
                    elif self.state == self.STATE_MENU:
                        self.running = False
                elif event.key == pygame.K_RETURN:
                    if self.state == self.STATE_MENU:
                        self.reset_game()
                        self.state = self.STATE_PLAYING
                    elif self.state == self.STATE_GAME_OVER:
                        self.reset_game()
                        self.state = self.STATE_PLAYING
                elif event.key == pygame.K_p:
                    if self.state == self.STATE_PLAYING:
                        self.state = self.STATE_PAUSED
                    elif self.state == self.STATE_PAUSED:
                        self.state = self.STATE_PLAYING
                elif event.key == pygame.K_b:
                    if self.state == self.STATE_PLAYING:
                        self._use_bomb()

    def update(self, dt):
        update_starfield(self.stars, SCREEN_WIDTH, SCREEN_HEIGHT)
        self.particles.update(dt)

        if self.state != self.STATE_PLAYING:
            return

        if self.wave_announce_timer > 0:
            self.wave_announce_timer -= dt * 1000

        keys = pygame.key.get_pressed()
        self.player.update(dt, keys, self.screen_rect)

        # Стрельба
        now = pygame.time.get_ticks()
        if keys[pygame.K_SPACE]:
            if self.player.shoot(self.bullets, now):
                self.particles.emit_spark(self.player.rect.centerx, self.player.rect.top,
                                          (150, 220, 255), 3, 2)

        # Спавн врагов
        lvl = self._get_level_settings()
        interval = ENEMY_SPAWN_INTERVAL * lvl['spawn_mult']
        if self.wave_announce_timer <= 0:
            self.spawn_timer += dt * 1000
            if self.spawn_timer >= interval:
                self.spawn_timer = 0
                self._spawn_enemy()

        # Обновление сущностей
        player_pos = self.player.rect.center
        for e in self.enemies:
            e.update(dt, player_pos, SCREEN_HEIGHT)
            e.try_shoot(self.bullets, player_pos)
        if self.boss and self.boss.alive:
            self.boss.update(dt, player_pos, self.bullets)
        self.bullets.update(dt)
        self.powerups.update(dt)

        # Трейл игрока
        if random.random() < 0.6:
            self.particles.emit_trail(self.player.rect.centerx, self.player.rect.bottom - 4,
                                      (100, 180, 255), 1)
        if self.player.shield > 0 and random.random() < 0.4:
            self.particles.emit_shield(self.player.rect.centerx, self.player.rect.centery,
                                       (150, 220, 255))

        self._handle_collisions()
        self._check_wave_complete()

    def draw(self):
        self.screen.fill(BLACK)
        draw_starfield(self.screen, self.stars)

        if self.state == self.STATE_MENU:
            self.ui.draw_menu(self.screen, self.stars)
            pygame.display.flip()
            return

        # Игровые объекты
        self.powerups.draw(self.screen)
        self.bullets.draw(self.screen)
        for e in self.enemies:
            self.screen.blit(e.image, e.rect)
            e.draw_hp_bar(self.screen)
        if self.boss and self.boss.alive:
            self.screen.blit(self.boss.image, self.boss.rect)
            self.boss.draw_hp_bar(self.screen, SCREEN_WIDTH)
        self.player.draw(self.screen)
        self.particles.draw(self.screen)

        # UI
        self.ui.draw_hud(self.screen, self.player, self.score, self.wave, self.highscore)

        # Бомбы
        draw_text = pygame.font.SysFont('consolas', 16).render
        bomb_txt = draw_text(f"BOMBS: {'*' * self.bombs}", True, (255, 100, 255))
        self.screen.blit(bomb_txt, (SCREEN_WIDTH - 130, SCREEN_HEIGHT - 95))

        # Объявление волны
        if self.wave_announce_timer > 0:
            self.ui.draw_wave_announce(self.screen, self.wave,
                                       self.wave % BOSS_WAVE_INTERVAL == 0)

        if self.state == self.STATE_PAUSED:
            self.ui.draw_pause(self.screen)
        elif self.state == self.STATE_GAME_OVER:
            self.ui.draw_game_over(self.screen, self.score, self.highscore, self.new_record)

        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
