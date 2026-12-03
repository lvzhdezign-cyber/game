import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, CYAN, RED, YELLOW, GRAY
from utils import draw_text, draw_text_outline


class UI:
    def __init__(self):
        self.font_big = pygame.font.SysFont('consolas', 56, bold=True)
        self.font_med = pygame.font.SysFont('consolas', 28, bold=True)
        self.font_small = pygame.font.SysFont('consolas', 18)
        self.font_tiny = pygame.font.SysFont('consolas', 14)
        self.notifications = []

    def notify(self, text, color=CYAN, duration=1500):
        self.notifications.append({
            'text': text,
            'color': color,
            'spawn': pygame.time.get_ticks(),
            'duration': duration,
        })

    def draw_hud(self, surface, player, score, wave, highscore):
        # Очки
        draw_text(surface, f"SCORE: {score}", 15, 10, self.font_small, YELLOW)
        draw_text(surface, f"BEST:  {highscore}", 15, 32, self.font_tiny, GRAY)
        draw_text(surface, f"WAVE:  {wave}", SCREEN_WIDTH - 130, 10, self.font_small, CYAN)

        # HP бар
        bar_x, bar_y = 15, SCREEN_HEIGHT - 40
        bar_w, bar_h = 220, 18
        pygame.draw.rect(surface, (40, 0, 0), (bar_x, bar_y, bar_w, bar_h))
        fill = int(bar_w * max(0, player.hp / player.max_hp))
        pygame.draw.rect(surface, (0, 200, 80), (bar_x, bar_y, fill, bar_h))
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_w, bar_h), 2)
        draw_text(surface, f"HP {int(player.hp)}/{player.max_hp}", bar_x + 6, bar_y - 1, self.font_tiny, WHITE)

        # Щит
        if player.max_shield > 0:
            s_y = bar_y - 22
            pygame.draw.rect(surface, (0, 20, 40), (bar_x, s_y, bar_w, 10))
            sfill = int(bar_w * (player.shield / player.max_shield))
            pygame.draw.rect(surface, (80, 180, 255), (bar_x, s_y, sfill, 10))
            pygame.draw.rect(surface, WHITE, (bar_x, s_y, bar_w, 10), 1)
            draw_text(surface, f"SHIELD {int(player.shield)}", bar_x + 6, s_y - 2, self.font_tiny, (150, 220, 255))

        # Жизни
        for i in range(player.lives):
            x = SCREEN_WIDTH - 30 - i * 28
            y = SCREEN_HEIGHT - 30
            pygame.draw.polygon(surface, (80, 150, 255), [
                (x, y - 10), (x + 10, y + 8), (x - 10, y + 8)
            ])
            pygame.draw.polygon(surface, WHITE, [
                (x, y - 10), (x + 10, y + 8), (x - 10, y + 8)
            ], 1)

        # Уровень оружия
        w_x = SCREEN_WIDTH - 130
        w_y = SCREEN_HEIGHT - 50
        draw_text(surface, f"WEAPON LV {player.weapon_level}", w_x, w_y, self.font_tiny, YELLOW)

        # Баффы
        buffs = []
        if player.rapid_fire_timer > 0:
            buffs.append(("RAPID", YELLOW, player.rapid_fire_timer))
        if player.spread_timer > 0:
            buffs.append(("SPREAD", (255, 150, 50), player.spread_timer))
        for i, (name, color, t) in enumerate(buffs):
            bx = SCREEN_WIDTH - 130
            by = SCREEN_HEIGHT - 75 - i * 18
            secs = max(0, t / 1000)
            draw_text(surface, f"{name} {secs:.1f}s", bx, by, self.font_tiny, color)

        # Уведомления
        now = pygame.time.get_ticks()
        alive_notifs = []
        for n in self.notifications:
            age = now - n['spawn']
            if age > n['duration']:
                continue
            alpha = 255
            if age > n['duration'] - 400:
                alpha = int(255 * (n['duration'] - age) / 400)
            alive_notifs.append(n)
            txt_surf = self.font_med.render(n['text'], True, n['color'])
            txt_surf.set_alpha(alpha)
            r = txt_surf.get_rect(center=(SCREEN_WIDTH // 2, 90 + alive_notifs.index(n) * 30))
            surface.blit(txt_surf, r)
        self.notifications = alive_notifs

    def draw_menu(self, surface, stars):
        surface.fill((0, 0, 10))
        from utils import draw_starfield
        draw_starfield(surface, stars)

        draw_text_outline(surface, "COSMIC DEFENDER", SCREEN_WIDTH // 2, 180,
                          self.font_big, CYAN, center=True)
        draw_text(surface, "Защити галактику от вторжения!", SCREEN_WIDTH // 2, 240,
                  self.font_small, WHITE, center=True)

        draw_text(surface, "[ENTER] — Начать игру", SCREEN_WIDTH // 2, 360,
                  self.font_med, YELLOW, center=True)
        draw_text(surface, "[ESC] — Выход", SCREEN_WIDTH // 2, 400,
                  self.font_small, WHITE, center=True)

        draw_text(surface, "Управление:", SCREEN_WIDTH // 2, 470,
                  self.font_small, CYAN, center=True)
        draw_text(surface, "WASD / Стрелки — движение", SCREEN_WIDTH // 2, 500,
                  self.font_small, WHITE, center=True)
        draw_text(surface, "Пробел — стрельба", SCREEN_WIDTH // 2, 525,
                  self.font_small, WHITE, center=True)
        draw_text(surface, "P — пауза    B — бомба (если есть)", SCREEN_WIDTH // 2, 550,
                  self.font_small, WHITE, center=True)

    def draw_pause(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))
        draw_text_outline(surface, "ПАУЗА", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40,
                          self.font_big, YELLOW, center=True)
        draw_text(surface, "[P] — продолжить", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20,
                  self.font_med, WHITE, center=True)
        draw_text(surface, "[ESC] — в меню", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60,
                  self.font_small, WHITE, center=True)

    def draw_game_over(self, surface, score, highscore, new_record):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        draw_text_outline(surface, "GAME OVER", SCREEN_WIDTH // 2, 200,
                          self.font_big, RED, center=True)
        draw_text(surface, f"Твой счёт: {score}", SCREEN_WIDTH // 2, 300,
                  self.font_med, WHITE, center=True)
        draw_text(surface, f"Рекорд: {highscore}", SCREEN_WIDTH // 2, 340,
                  self.font_med, YELLOW, center=True)
        if new_record:
            draw_text_outline(surface, "НОВЫЙ РЕКОРД!", SCREEN_WIDTH // 2, 390,
                              self.font_med, (255, 220, 50), center=True)

        draw_text(surface, "[ENTER] — заново", SCREEN_WIDTH // 2, 470,
                  self.font_med, CYAN, center=True)
        draw_text(surface, "[ESC] — в меню", SCREEN_WIDTH // 2, 510,
                  self.font_small, WHITE, center=True)

    def draw_wave_announce(self, surface, wave, is_boss):
        text = f"WAVE {wave}" if not is_boss else f"WARNING: BOSS WAVE {wave}"
        color = RED if is_boss else CYAN
        draw_text_outline(surface, text, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40,
                          self.font_big, color, center=True)
