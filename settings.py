# Настройки игры
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 650
FPS = 60
TITLE = "Cosmic Defender"

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (220, 50, 50)
GREEN = (50, 220, 80)
BLUE = (50, 120, 220)
YELLOW = (255, 220, 50)
CYAN = (50, 220, 220)
MAGENTA = (220, 50, 220)
ORANGE = (255, 150, 50)
GRAY = (120, 120, 120)
DARK_GRAY = (40, 40, 40)

# Игрок
PLAYER_SPEED = 5
PLAYER_SHOOT_COOLDOWN = 200  # мс
PLAYER_MAX_HP = 100
PLAYER_INVINCIBLE_TIME = 1500  # мс

# Пули
BULLET_SPEED = 10
ENEMY_BULLET_SPEED = 5

# Враги
ENEMY_SPAWN_INTERVAL = 1200  # мс
ENEMY_TYPES = {
    'scout':    {'hp': 1, 'speed': 2.5, 'score': 10, 'color': GREEN,  'shoots': False},
    'fighter':  {'hp': 2, 'speed': 2.0, 'score': 25, 'color': YELLOW, 'shoots': True},
    'tank':     {'hp': 5, 'speed': 1.2, 'score': 50, 'color': ORANGE, 'shoots': True},
    'kamikaze': {'hp': 1, 'speed': 4.5, 'score': 30, 'color': RED,    'shoots': False},
    'sniper':   {'hp': 2, 'speed': 1.0, 'score': 40, 'color': MAGENTA,'shoots': True},
}

# Босс
BOSS_HP_BASE = 80
BOSS_HP_PER_LEVEL = 30
BOSS_SCORE = 500
BOSS_WAVE_INTERVAL = 5  # каждые N волн

# Бонусы
POWERUP_CHANCE = 0.15
POWERUP_SPEED = 2
POWERUP_LIFETIME = 8000  # мс
POWERUP_TYPES = ['heal', 'shield', 'rapid', 'spread', 'bomb']

# Уровни сложности
LEVELS = [
    {'wave': 1,  'enemy_speed_mult': 1.0, 'spawn_mult': 1.0, 'max_enemies': 8},
    {'wave': 2,  'enemy_speed_mult': 1.05,'spawn_mult': 0.95,'max_enemies': 10},
    {'wave': 3,  'enemy_speed_mult': 1.1, 'spawn_mult': 0.9, 'max_enemies': 12},
    {'wave': 4,  'enemy_speed_mult': 1.15,'spawn_mult': 0.85,'max_enemies': 14},
    {'wave': 5,  'enemy_speed_mult': 1.2, 'spawn_mult': 0.8, 'max_enemies': 16},
    {'wave': 6,  'enemy_speed_mult': 1.25,'spawn_mult': 0.75,'max_enemies': 18},
    {'wave': 7,  'enemy_speed_mult': 1.3, 'spawn_mult': 0.7, 'max_enemies': 20},
    {'wave': 8,  'enemy_speed_mult': 1.35,'spawn_mult': 0.65,'max_enemies': 22},
    {'wave': 9,  'enemy_speed_mult': 1.4, 'spawn_mult': 0.6, 'max_enemies': 24},
    {'wave': 10, 'enemy_speed_mult': 1.5, 'spawn_mult': 0.55,'max_enemies': 26},
]

# Частицы
MAX_PARTICLES = 400
PARTICLE_LIFETIME = 600

# Звёзды фона
NUM_STARS = 150
