import random
import pygame
from settings import WIDTH, HEIGHT, COLORS

class Player:
    def __init__(self, x, y, speed):
        self.rect = pygame.Rect(x, y, 28, 30)
        self.speed = speed
        self.lives = 3
        self.invulnerable = 0

    def move(self, keys, obstacles):
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071
        old = self.rect.copy()
        self.rect.x += int(dx * self.speed)
        self.rect.y += int(dy * self.speed)
        self.rect.clamp_ip(pygame.Rect(18, 78, WIDTH - 36, HEIGHT - 100))
        for obstacle in obstacles:
            if self.rect.colliderect(obstacle):
                self.rect = old
                break

    def draw(self, surface):
        if self.invulnerable > 0 and (self.invulnerable // 5) % 2 == 0:
            return
        pygame.draw.polygon(surface, COLORS["green"], [
            (self.rect.centerx, self.rect.top),
            (self.rect.right, self.rect.bottom),
            (self.rect.centerx, self.rect.bottom - 7),
            (self.rect.left, self.rect.bottom)
        ])
        pygame.draw.circle(surface, COLORS["white"], (self.rect.centerx, self.rect.centery), 4)

class Enemy:
    def __init__(self, x, y, speed, bounds=None):
        self.rect = pygame.Rect(x, y, 25, 25)
        self.speed = speed
        self.direction = random.choice([-1, 1])
        self.bounds = bounds or pygame.Rect(20, 85, WIDTH - 40, HEIGHT - 115)

    def update(self):
        self.rect.x += self.speed * self.direction
        if self.rect.left < self.bounds.left or self.rect.right > self.bounds.right:
            self.direction *= -1

    def draw(self, surface):
        pygame.draw.circle(surface, COLORS["red"], self.rect.center, 13)
        pygame.draw.circle(surface, COLORS["yellow"], (self.rect.centerx - 4, self.rect.centery - 3), 3)

class Collectible:
    def __init__(self, x, y, kind="orb"):
        self.rect = pygame.Rect(x, y, 17, 17)
        self.kind = kind

    def draw(self, surface):
        color = {
            "orb": COLORS["cyan"],
            "shard": COLORS["yellow"],
            "shield": COLORS["cyan"],
            "speed": COLORS["green"],
            "rapid": COLORS["orange"],
        }.get(self.kind, COLORS["yellow"])
        pygame.draw.circle(surface, color, self.rect.center, 9)
        pygame.draw.circle(surface, COLORS["white"], self.rect.center, 3)
        if self.kind in ("shield", "speed", "rapid"):
            symbol = {"shield": "S", "speed": "V", "rapid": "R"}[self.kind]
            font = pygame.font.SysFont("dejavusans", 12, bold=True)
            image = font.render(symbol, True, COLORS["dark"])
            surface.blit(image, image.get_rect(center=self.rect.center))

class FallingRock:
    def __init__(self, speed):
        self.speed = speed
        self.reset(random.randint(-HEIGHT, -20))

    def reset(self, y=-20):
        self.rect = pygame.Rect(random.randint(25, WIDTH - 40), y, random.randint(13, 25), random.randint(15, 28))
        self.speed_y = self.speed * random.uniform(0.8, 1.35)

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.top > HEIGHT:
            self.reset()

    def draw(self, surface):
        pygame.draw.polygon(surface, COLORS["orange"], [
            self.rect.midtop, self.rect.topright, self.rect.bottomright,
            self.rect.midbottom, self.rect.bottomleft, self.rect.topleft
        ])


class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x - 3, y - 10, 6, 14)
        self.speed = 10

    def update(self):
        self.rect.y -= self.speed

    def draw(self, surface):
        pygame.draw.rect(surface, COLORS["cyan"], self.rect, border_radius=3)
        pygame.draw.circle(surface, COLORS["white"], self.rect.midtop, 3)


class Asteroid:
    """Asteroide arcade que se divide em dois fragmentos ao ser atingido."""
    def __init__(self, x=None, y=None, size=3, velocity=None):
        self.size = size
        self.radius = {3: 29, 2: 19, 1: 11}[size]
        if x is None:
            side = random.choice(("top", "left", "right", "bottom"))
            if side == "top":
                x, y = random.randint(20, WIDTH-20), 72
            elif side == "bottom":
                x, y = random.randint(20, WIDTH-20), HEIGHT-20
            elif side == "left":
                x, y = 20, random.randint(85, HEIGHT-20)
            else:
                x, y = WIDTH-20, random.randint(85, HEIGHT-20)
        self.x, self.y = float(x), float(y)
        if velocity is None:
            angle = random.uniform(0, 2 * 3.14159)
            speed = random.uniform(1.5, 3.0) + (3-size)*0.55
            velocity = (speed * pygame.math.Vector2(1, 0).rotate_rad(angle).x,
                        speed * pygame.math.Vector2(1, 0).rotate_rad(angle).y)
        self.vx, self.vy = velocity
        self.points = []
        for i in range(10):
            import math
            angle = math.tau * i / 10
            r = self.radius * random.uniform(0.78, 1.18)
            self.points.append((math.cos(angle)*r, math.sin(angle)*r))
        self.rect = pygame.Rect(0, 0, self.radius*2, self.radius*2)
        self.rect.center = (round(self.x), round(self.y))

    def update(self):
        self.x += self.vx
        self.y += self.vy
        # Asteroides reaparecem pela borda oposta, como no arcade clássico.
        if self.x < -self.radius: self.x = WIDTH + self.radius
        elif self.x > WIDTH + self.radius: self.x = -self.radius
        if self.y < 72 - self.radius: self.y = HEIGHT + self.radius
        elif self.y > HEIGHT + self.radius: self.y = 72 - self.radius
        self.rect.center = (round(self.x), round(self.y))

    def split(self):
        if self.size <= 1:
            return []
        children = []
        for direction in (-1, 1):
            angle = random.uniform(-0.9, 0.9) + (0 if direction == 1 else 3.14159)
            speed = random.uniform(2.0, 3.5)
            import math
            children.append(Asteroid(
                self.x, self.y, self.size - 1,
                (math.cos(angle)*speed, math.sin(angle)*speed)
            ))
        return children

    def draw(self, surface):
        vertices = [(round(self.x+dx), round(self.y+dy)) for dx, dy in self.points]
        pygame.draw.polygon(surface, (132, 143, 153), vertices)
        pygame.draw.polygon(surface, (205, 151, 105), vertices, 2)
        pygame.draw.circle(surface, (91, 101, 112),
                           (round(self.x- self.radius*0.25), round(self.y-self.radius*0.15)),
                           max(2, self.radius//5))


class Seeker:
    def __init__(self, x, y, speed):
        self.rect = pygame.Rect(x, y, 28, 28)
        self.speed = speed

    def update(self, target):
        direction = pygame.math.Vector2(target.center) - self.rect.center
        if direction.length_squared():
            direction.scale_to_length(self.speed)
            self.rect.x += round(direction.x)
            self.rect.y += round(direction.y)

    def draw(self, surface):
        pygame.draw.circle(surface, COLORS["red"], self.rect.center, 14)
        pygame.draw.circle(surface, COLORS["orange"], self.rect.center, 6)


class Boss:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - 48, 105, 96, 58)
        self.health = 18
        self.max_health = self.health
        self.speed = 3
        self.direction = 1

    def update(self):
        self.rect.x += self.speed * self.direction
        if self.rect.left < 45 or self.rect.right > WIDTH - 45:
            self.direction *= -1

    def draw(self, surface):
        pygame.draw.rect(surface, COLORS["red"], self.rect, border_radius=18)
        pygame.draw.circle(surface, COLORS["yellow"], (self.rect.centerx - 22, self.rect.centery), 7)
        pygame.draw.circle(surface, COLORS["yellow"], (self.rect.centerx + 22, self.rect.centery), 7)
        bar = pygame.Rect(self.rect.left, self.rect.top - 13, self.rect.width, 7)
        pygame.draw.rect(surface, COLORS["dark"], bar, border_radius=3)
        health_bar = bar.copy()
        health_bar.width = round(bar.width * self.health / self.max_health)
        pygame.draw.rect(surface, COLORS["green"], health_bar, border_radius=3)


class BossProjectile:
    def __init__(self, x, y, target):
        self.rect = pygame.Rect(x - 6, y - 6, 12, 12)
        direction = pygame.math.Vector2(target) - pygame.math.Vector2(x, y)
        if direction.length_squared():
            direction.scale_to_length(4)
        self.velocity = direction

    def update(self):
        self.rect.x += round(self.velocity.x)
        self.rect.y += round(self.velocity.y)

    def draw(self, surface):
        pygame.draw.circle(surface, COLORS["orange"], self.rect.center, 7)
        pygame.draw.circle(surface, COLORS["yellow"], self.rect.center, 3)
