import pygame
import random
import math
from settings import MAX_PARTICLES, PARTICLE_LIFETIME


class Particle:
    def __init__(self, x, y, vx, vy, color, lifetime, size=2, fade=True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size
        self.fade = fade
        self.alive = True

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.98
        self.vy *= 0.98
        self.lifetime -= dt * 1000
        if self.lifetime <= 0:
            self.alive = False

    def draw(self, surface):
        if not self.alive:
            return
        alpha = 1.0
        if self.fade:
            alpha = max(0, self.lifetime / self.max_lifetime)
        r = max(1, int(self.size * alpha))
        c = tuple(int(ch * alpha) for ch in self.color)
        pygame.draw.circle(surface, c, (int(self.x), int(self.y)), r)


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit_explosion(self, x, y, color, count=30, power=5):
        for _ in range(count):
            if len(self.particles) >= MAX_PARTICLES:
                self.particles.pop(0)
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(0.5, power)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            lifetime = random.uniform(PARTICLE_LIFETIME * 0.5, PARTICLE_LIFETIME)
            size = random.uniform(1, 3)
            c = (
                max(0, min(255, color[0] + random.randint(-30, 30))),
                max(0, min(255, color[1] + random.randint(-30, 30))),
                max(0, min(255, color[2] + random.randint(-30, 30))),
            )
            self.particles.append(Particle(x, y, vx, vy, c, lifetime, size))

    def emit_spark(self, x, y, color, count=8, power=3):
        for _ in range(count):
            if len(self.particles) >= MAX_PARTICLES:
                self.particles.pop(0)
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, power)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append(
                Particle(x, y, vx, vy, color, random.uniform(150, 350), 1.5)
            )

    def emit_trail(self, x, y, color, count=2):
        for _ in range(count):
            if len(self.particles) >= MAX_PARTICLES:
                self.particles.pop(0)
            vx = random.uniform(-0.3, 0.3)
            vy = random.uniform(0.5, 1.5)
            self.particles.append(
                Particle(x, y, vx, vy, color, random.uniform(200, 400), 1.5)
            )

    def emit_shield(self, x, y, color):
        if len(self.particles) >= MAX_PARTICLES:
            self.particles.pop(0)
        angle = random.uniform(0, math.pi * 2)
        radius = 28
        px = x + math.cos(angle) * radius
        py = y + math.sin(angle) * radius
        vx = math.cos(angle) * 0.5
        vy = math.sin(angle) * 0.5
        self.particles.append(Particle(px, py, vx, vy, color, 300, 1.5))

    def update(self, dt):
        for p in self.particles[:]:
            p.update(dt)
            if not p.alive:
                self.particles.remove(p)

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)

    def clear(self):
        self.particles.clear()
