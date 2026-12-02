import pygame
import random
import logging
from settings import WIDTH, HEIGHT, FPS, COLORS, DIFFICULTIES
from entities import (
    Player, Enemy, Collectible, FallingRock, Bullet, Asteroid,
    Seeker, Boss, BossProjectile,
)

logger = logging.getLogger("game")

class Game:
    """Controla estados, regras, fases e interface do jogo."""

    def __init__(self, screen, clock, database):
        self.screen = screen
        self.clock = clock
        self.db = database
        self.font = pygame.font.SysFont("dejavusans", 22)
        self.small = pygame.font.SysFont("dejavusans", 16)
        self.big = pygame.font.SysFont("dejavusans", 48, bold=True)
        self.state = "menu"
        self.difficulty = "Médio"
        self.player_name = ""
        self.score = 0
        self.phase = 1
        self.remaining = 0
        self.message = ""
        self.message_until = 0
        self.score_save_error = False
        self.reset_game()

    def reset_game(self):
        config = DIFFICULTIES[self.difficulty]
        self.player = Player(70, HEIGHT // 2, config["player_speed"])
        self.base_player_speed = config["player_speed"]
        self.enemies = []
        for _ in range(config["enemy_count"]):
            self.enemies.append(Enemy(random.randint(230, 780), random.randint(120, 530), config["enemy_speed"]))
        self.obstacles = []
        for _ in range(config["obstacle_count"]):
            rect = pygame.Rect(random.randint(150, 850), random.randint(110, 550), 35, 35)
            if not rect.colliderect(pygame.Rect(35, 80, 100, 100)):
                self.obstacles.append(rect)
        self.collectibles = []
        self.rocks = []
        self.bullets = []
        self.asteroids = []
        self.barriers = []
        self.seekers = []
        self.boss = None
        self.boss_projectiles = []
        self.ability_item = None
        self.active_ability = None
        self.ability_until = 0
        self.last_shot = 0
        self.last_asteroid_spawn = 0
        self.last_boss_shot = 0
        self.phase = 1
        self.score = 0
        self.remaining = config["time"]
        self.phase_start_ticks = pygame.time.get_ticks()
        self.last_second = pygame.time.get_ticks()
        self.spawn_collectibles(5, "orb")
        logger.info("Nova partida: dificuldade=%s", self.difficulty)

    def spawn_collectibles(self, amount, kind):
        self.collectibles = []
        for _ in range(amount):
            for attempt in range(100):
                x, y = random.randint(55, WIDTH - 55), random.randint(100, HEIGHT - 65)
                rect = pygame.Rect(x, y, 18, 18)
                if not any(rect.colliderect(o) for o in self.obstacles):
                    self.collectibles.append(Collectible(x, y, kind))
                    break

    def draw_text(self, text, x, y, font=None, color=None, center=False):
        image = (font or self.font).render(str(text), True, color or COLORS["white"])
        rect = image.get_rect()
        if center:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(image, rect)

    def button(self, text, y, selected=False):
        rect = pygame.Rect(WIDTH // 2 - 155, y, 310, 48)
        pygame.draw.rect(self.screen, COLORS["green"] if selected else COLORS["panel"], rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS["green"], rect, 2, border_radius=10)
        self.draw_text(text, rect.centerx, rect.centery, self.font,
                       COLORS["dark"] if selected else COLORS["white"], center=True)
        return rect

    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.handle_event(event)
            self.update()
            self.draw()
            pygame.display.flip()
        logger.info("Aplicação encerrada")

    def handle_event(self, event):
        if self.state == "menu" and event.type == pygame.MOUSEBUTTONDOWN:
            x, y = event.pos
            if self.button_rects[0].collidepoint(x, y):
                self.player_name = ""
                self.state = "name"
            elif self.button_rects[1].collidepoint(x, y):
                self.state = "difficulty"
            elif self.button_rects[2].collidepoint(x, y):
                self.state = "ranking"
            elif self.button_rects[3].collidepoint(x, y):
                self.state = "quit"
        elif self.state == "difficulty":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = "menu"
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self.difficulty = {pygame.K_1: "Fácil", pygame.K_2: "Médio", pygame.K_3: "Difícil"}[event.key]
                    self.state = "menu"
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for i, rect in enumerate(self.difficulty_rects):
                    if rect.collidepoint(event.pos):
                        self.difficulty = ["Fácil", "Médio", "Difícil"][i]
                        self.state = "menu"
        elif self.state == "name":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and self.player_name.strip():
                    self.reset_game()
                    self.state = "playing"
                elif event.key == pygame.K_BACKSPACE:
                    self.player_name = self.player_name[:-1]
                elif event.unicode.isprintable() and len(self.player_name) < 18:
                    self.player_name += event.unicode
        elif self.state == "ranking" and event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            self.state = "menu"
        elif self.state in ("won", "lost") and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self.state = "menu"
            elif event.key == pygame.K_ESCAPE:
                self.state = "quit"
        elif self.state == "playing" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = "menu"

    def update(self):
        if self.state != "playing":
            return
        now = pygame.time.get_ticks()
        if now - self.last_second >= 1000:
            self.remaining -= 1
            self.last_second = now
        if self.remaining <= 0:
            if self.phase == 3:
                self.start_phase_four(now)
            else:
                self.finish(False)
                return
        if self.active_ability and now >= self.ability_until:
            self.active_ability = None
        self.player.speed = self.base_player_speed * (
            1.55 if self.active_ability == "speed" else 1
        )
        for barrier in self.barriers:
            barrier["rect"].y += barrier["direction"] * 2
            if barrier["rect"].top <= barrier["top"] or barrier["rect"].bottom >= barrier["bottom"]:
                barrier["direction"] *= -1
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] and self.phase in (3, 6):
            cooldown = 90 if self.active_ability == "rapid" else 230
            if now - self.last_shot >= cooldown:
                self.bullets.append(Bullet(self.player.rect.centerx, self.player.rect.top))
                self.last_shot = now
        self.player.move(keys, self.obstacles + [barrier["rect"] for barrier in self.barriers])
        if self.player.invulnerable > 0:
            self.player.invulnerable -= 1
        self.update_ability_pickup(now)

        if self.phase == 1:
            for enemy in self.enemies:
                enemy.update()
                if self.player.rect.colliderect(enemy.rect):
                    self.hit_player()
            for item in self.collectibles[:]:
                if self.player.rect.colliderect(item.rect):
                    self.collectibles.remove(item)
                    self.score += 100
            if not self.collectibles:
                self.phase = 2
                self.obstacles = []
                self.enemies = []
                config = DIFFICULTIES[self.difficulty]
                self.rocks = [FallingRock(config["enemy_speed"] + 1.5) for _ in range(config["obstacle_count"])]
                self.spawn_collectibles(8, "shard")
                self.remaining += 25
                logger.info("Jogador avançou para a fase 2")
        elif self.phase == 2:
            for rock in self.rocks:
                rock.update()
                if self.player.rect.colliderect(rock.rect):
                    self.hit_player()
                    rock.reset(-30)
            for item in self.collectibles[:]:
                if self.player.rect.colliderect(item.rect):
                    self.collectibles.remove(item)
                    self.score += 150
            if not self.collectibles:
                self.phase = 3
                self.rocks = []
                self.collectibles = []
                self.bullets = []
                self.asteroids = [Asteroid() for _ in range(8)]
                self.remaining = 90
                self.last_second = now
                self.last_asteroid_spawn = now
                self.last_shot = 0
                logger.info("Jogador avançou para a fase 3: sobrevivência arcade")
        elif self.phase == 3:
            # Fase 3: sobreviva por 90 segundos e destrua os asteroides.
            if now - self.last_asteroid_spawn >= 720 and len(self.asteroids) < 26:
                self.asteroids.append(Asteroid())
                self.last_asteroid_spawn = now
            for asteroid in self.asteroids:
                asteroid.update()
                if self.player.rect.colliderect(asteroid.rect):
                    self.hit_player()
            for bullet in self.bullets[:]:
                bullet.update()
                if bullet.rect.bottom < 65:
                    self.bullets.remove(bullet)
                    continue
                for asteroid in self.asteroids[:]:
                    if bullet.rect.colliderect(asteroid.rect):
                        self.bullets.remove(bullet)
                        self.asteroids.remove(asteroid)
                        fragments = asteroid.split()
                        self.asteroids.extend(fragments)
                        self.score += {3: 30, 2: 60, 1: 100}[asteroid.size]
                        break
        elif self.phase == 4:
            for item in self.collectibles[:]:
                if self.player.rect.colliderect(item.rect):
                    self.collectibles.remove(item)
                    self.score += 175
            if not self.collectibles:
                self.start_phase_five(now)
        elif self.phase == 5:
            for seeker in self.seekers:
                seeker.update(self.player.rect)
                if self.player.rect.colliderect(seeker.rect):
                    self.hit_player()
                    if self.state != "playing":
                        return
            for item in self.collectibles[:]:
                if self.player.rect.colliderect(item.rect):
                    self.collectibles.remove(item)
                    self.score += 200
            if not self.collectibles:
                self.start_phase_six(now)
        elif self.phase == 6:
            self.boss.update()
            if self.player.rect.colliderect(self.boss.rect):
                self.hit_player()
                if self.state != "playing":
                    return
            if now - self.last_boss_shot >= 1350:
                self.boss_projectiles.append(
                    BossProjectile(self.boss.rect.centerx, self.boss.rect.bottom, self.player.rect.center)
                )
                self.last_boss_shot = now
            for projectile in self.boss_projectiles[:]:
                projectile.update()
                if projectile.rect.top > HEIGHT or projectile.rect.right < 0 or projectile.rect.left > WIDTH:
                    self.boss_projectiles.remove(projectile)
                elif self.player.rect.colliderect(projectile.rect):
                    self.boss_projectiles.remove(projectile)
                    self.hit_player()
                    if self.state != "playing":
                        return
            for bullet in self.bullets[:]:
                bullet.update()
                if bullet.rect.bottom < 65:
                    self.bullets.remove(bullet)
                elif bullet.rect.colliderect(self.boss.rect):
                    self.bullets.remove(bullet)
                    self.boss.health -= 1
                    self.score += 50
                    if self.boss.health <= 0:
                        self.finish(True)
                        return

    def update_ability_pickup(self, now):
        if self.ability_item and self.player.rect.colliderect(self.ability_item.rect):
            self.active_ability = self.ability_item.kind
            self.ability_until = now + 8000
            self.score += 100
            self.ability_item = None
            logger.info("Habilidade coletada: %s", self.active_ability)

    def spawn_ability(self, kind):
        for _ in range(100):
            x, y = random.randint(55, WIDTH - 55), random.randint(105, HEIGHT - 65)
            item = Collectible(x, y, kind)
            if not any(item.rect.colliderect(obstacle) for obstacle in self.obstacles):
                self.ability_item = item
                return
        self.ability_item = Collectible(WIDTH // 2, HEIGHT // 2, kind)

    def start_phase_four(self, now):
        self.phase = 4
        self.enemies = []
        self.rocks = []
        self.asteroids = []
        self.bullets = []
        self.collectibles = []
        self.obstacles = []
        self.barriers = [
            {"rect": pygame.Rect(220, 180, 190, 18), "top": 100, "bottom": 430, "direction": 1},
            {"rect": pygame.Rect(550, 360, 190, 18), "top": 170, "bottom": 550, "direction": -1},
        ]
        self.spawn_collectibles(6, "shard")
        self.spawn_ability("shield")
        self.remaining += 45
        self.last_second = now
        logger.info("Jogador avançou para a fase 4: fendas móveis")

    def start_phase_five(self, now):
        self.phase = 5
        self.barriers = []
        self.collectibles = []
        self.seekers = [
            Seeker(120, 120, 1.7),
            Seeker(WIDTH - 150, HEIGHT - 150, 2.0),
        ]
        self.spawn_collectibles(6, "orb")
        self.spawn_ability("speed")
        self.remaining += 45
        self.last_second = now
        logger.info("Jogador avançou para a fase 5: guardiões perseguidores")

    def start_phase_six(self, now):
        self.phase = 6
        self.seekers = []
        self.collectibles = []
        self.boss = Boss()
        self.boss_projectiles = []
        self.bullets = []
        self.spawn_ability("rapid")
        self.remaining = 90
        self.last_second = now
        self.last_shot = 0
        self.last_boss_shot = now
        logger.info("Jogador avançou para a fase 6: chefe da fenda")

    def hit_player(self):
        if self.player.invulnerable == 0:
            if self.active_ability == "shield":
                self.active_ability = None
                self.ability_until = 0
                self.player.invulnerable = 75
                logger.info("Escudo absorveu um impacto")
                return
            self.player.lives -= 1
            self.player.invulnerable = 75
            logger.info("Jogador atingido; vidas restantes=%s", self.player.lives)
            if self.player.lives <= 0:
                self.finish(False)

    def finish(self, won):
        if won:
            bonus = max(0, self.remaining) * 10 + self.player.lives * 200
            self.score += bonus
            self.score_save_error = False
            try:
                self.db.save_score(self.player_name or "Anônimo", self.score, self.difficulty)
            except Exception:
                self.score_save_error = True
                logger.exception("Não foi possível persistir o recorde")
            self.state = "won"
            logger.info("Partida vencida: score=%s", self.score)
        else:
            self.state = "lost"
            logger.info("Partida encerrada: derrota; score=%s", self.score)

    def draw_background(self):
        self.screen.fill(COLORS["background"])
        for x in range(0, WIDTH, 48):
            pygame.draw.line(self.screen, (19, 32, 46), (x, 70), (x, HEIGHT), 1)
        for y in range(70, HEIGHT, 48):
            pygame.draw.line(self.screen, (19, 32, 46), (0, y), (WIDTH, y), 1)

    def draw_menu(self):
        self.draw_background()
        self.draw_text("ECO-RIFT", WIDTH // 2, 105, self.big, COLORS["green"], True)
        self.draw_text("Guardiões da última semente", WIDTH // 2, 153, self.font, COLORS["muted"], True)
        self.draw_text(f"Dificuldade atual: {self.difficulty}", WIDTH // 2, 205, self.small, COLORS["yellow"], True)
        self.button("Iniciar jogo", 255)
        self.button("Selecionar dificuldade", 315)
        self.button("Ver ranking", 375)
        self.button("Sair", 435)
        self.button_rects = [pygame.Rect(WIDTH//2-155, y, 310, 48) for y in (255,315,375,435)]
        self.draw_text("WASD / setas para mover • ESC para voltar ao menu", WIDTH // 2, 555, self.small, COLORS["muted"], True)

    def draw_difficulty(self):
        self.draw_background()
        self.draw_text("SELECIONE A DIFICULDADE", WIDTH//2, 145, self.big, COLORS["green"], True)
        self.difficulty_rects = []
        for i, name in enumerate(("Fácil", "Médio", "Difícil")):
            rect = self.button(f"{i+1} — {name}", 245 + i*75, name == self.difficulty)
            self.difficulty_rects.append(rect)
        self.draw_text("Também é possível usar as teclas 1, 2 e 3. ESC volta.", WIDTH//2, 520, self.small, COLORS["muted"], True)

    def draw_name(self):
        self.draw_background()
        self.draw_text("QUAL É O SEU NOME?", WIDTH//2, 210, self.big, COLORS["green"], True)
        pygame.draw.rect(self.screen, COLORS["panel"], (WIDTH//2-210, 285, 420, 58), border_radius=8)
        self.draw_text(self.player_name + ("|" if pygame.time.get_ticks()//450%2 else ""), WIDTH//2, 314, self.font, COLORS["white"], True)
        self.draw_text("Digite seu nome e pressione ENTER", WIDTH//2, 390, self.small, COLORS["muted"], True)

    def draw_game(self):
        self.draw_background()
        pygame.draw.rect(self.screen, COLORS["panel"], (0, 0, WIDTH, 65))
        self.draw_text(f"FASE {self.phase}", 22, 20, self.font, COLORS["green"])
        self.draw_text(f"Pontuação: {self.score}", 170, 20, self.font)
        self.draw_text(f"Vidas: {self.player.lives}", 390, 20, self.font, COLORS["red"])
        self.draw_text(f"Tempo: {self.remaining}s", 535, 20, self.font, COLORS["yellow"])
        if self.phase == 3:
            self.draw_text(f"Asteroides: {len(self.asteroids)}", 690, 20, self.small, COLORS["orange"])
        self.draw_text(self.difficulty, 820, 20, self.small, COLORS["muted"])
        for obstacle in self.obstacles:
            pygame.draw.rect(self.screen, (86, 103, 112), obstacle, border_radius=5)
            pygame.draw.rect(self.screen, (125, 148, 151), obstacle, 2, border_radius=5)
        for barrier in self.barriers:
            pygame.draw.rect(self.screen, COLORS["cyan"], barrier["rect"], border_radius=6)
            pygame.draw.rect(self.screen, COLORS["white"], barrier["rect"], 2, border_radius=6)
        for item in self.collectibles:
            item.draw(self.screen)
        if self.ability_item:
            self.ability_item.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        for rock in self.rocks:
            rock.draw(self.screen)
        for asteroid in self.asteroids:
            asteroid.draw(self.screen)
        for seeker in self.seekers:
            seeker.draw(self.screen)
        if self.boss:
            self.boss.draw(self.screen)
        for projectile in self.boss_projectiles:
            projectile.draw(self.screen)
        for bullet in self.bullets:
            bullet.draw(self.screen)
        self.player.draw(self.screen)
        if self.phase == 1:
            hint = "Colete os 5 núcleos e evite os drones."
        elif self.phase == 2:
            hint = "Colete os 8 fragmentos e desvie da chuva de meteoros."
        elif self.phase == 3:
            hint = "SOBREVIVA 90 SEGUNDOS! WASD/setas: mover • ESPAÇO: atirar • Destrua os asteroides!"
        elif self.phase == 4:
            hint = "FENDAS: atravesse as barreiras móveis e colete 6 fragmentos. Escudo S: absorve um impacto."
        elif self.phase == 5:
            hint = "GUARDIÕES: fuja dos perseguidores e colete 6 núcleos. Velocidade V: acelera por 8s."
        else:
            hint = "CHEFE: desvie dos projéteis e atire com ESPAÇO. Disparo rápido R: acelera por 8s."
        self.draw_text(hint, WIDTH//2, HEIGHT-22, self.small, COLORS["muted"], True)
        if self.active_ability:
            label = {"shield": "Escudo", "speed": "Velocidade", "rapid": "Disparo rápido"}[self.active_ability]
            seconds = max(0, (self.ability_until - pygame.time.get_ticks()) // 1000)
            self.draw_text(f"Habilidade: {label} ({seconds}s)", WIDTH//2, HEIGHT-43,
                           self.small, COLORS["green"], True)
        if self.phase == 6 and self.boss:
            self.draw_text(f"Chefe: {self.boss.health}/{self.boss.max_health}", 690, 20,
                           self.small, COLORS["orange"])

    def draw_ranking(self):
        self.draw_background()
        self.draw_text("RANKING — MELHORES SOBREVIVENTES", WIDTH//2, 95, self.big, COLORS["green"], True)
        self.draw_text("JOGADOR", 135, 175, self.small, COLORS["muted"])
        self.draw_text("PONTOS", 430, 175, self.small, COLORS["muted"])
        self.draw_text("NÍVEL", 580, 175, self.small, COLORS["muted"])
        self.draw_text("DATA", 710, 175, self.small, COLORS["muted"])
        ranking_error = False
        try:
            rows = self.db.top_scores(10)
        except Exception:
            ranking_error = True
            logger.exception("Não foi possível exibir o ranking")
            self.draw_text("Não foi possível carregar o ranking. Consulte error.log.",
                           WIDTH//2, 275, self.small, COLORS["red"], True)
            rows = []
        if not rows and not ranking_error:
            self.draw_text("Ainda não há pontuações registradas.", WIDTH//2, 275,
                           self.font, COLORS["muted"], True)
        for i, row in enumerate(rows):
            y = 215 + i*34
            self.draw_text(f"{i+1:02}. {row[0]}", 135, y, self.small)
            self.draw_text(row[1], 430, y, self.small, COLORS["yellow"])
            self.draw_text(row[2], 580, y, self.small)
            self.draw_text(row[3], 710, y, self.small, COLORS["muted"])
        self.draw_text("Pressione ENTER ou ESC para voltar", WIDTH//2, 585, self.small, COLORS["muted"], True)

    def draw_end(self, won):
        self.draw_background()
        title = "MISSÃO CUMPRIDA!" if won else "A SEMENTE FOI PERDIDA"
        color = COLORS["green"] if won else COLORS["red"]
        self.draw_text(title, WIDTH//2, 205, self.big, color, True)
        self.draw_text(f"Jogador: {self.player_name}", WIDTH//2, 290, self.font, COLORS["white"], True)
        self.draw_text(f"Pontuação final: {self.score}", WIDTH//2, 335, self.font, COLORS["yellow"], True)
        if won:
            status = "Falha ao salvar no ranking; consulte error.log." if self.score_save_error else "Pontuação salva no ranking."
            self.draw_text(status, WIDTH//2, 380, self.small,
                           COLORS["red"] if self.score_save_error else COLORS["green"], True)
        self.draw_text("Pressione ENTER para voltar ao menu • ESC para sair", WIDTH//2, 440, self.small, COLORS["muted"], True)

    def draw(self):
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "difficulty":
            self.draw_difficulty()
        elif self.state == "name":
            self.draw_name()
        elif self.state == "playing":
            self.draw_game()
        elif self.state == "ranking":
            self.draw_ranking()
        elif self.state == "won":
            self.draw_end(True)
        elif self.state == "lost":
            self.draw_end(False)
        elif self.state == "quit":
            pygame.event.post(pygame.event.Event(pygame.QUIT))
