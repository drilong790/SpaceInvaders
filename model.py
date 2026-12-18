import json
import random
from pathlib import Path

import pygame

from settings import CYAN, HEIGHT, PINK, WIDTH, YELLOW


class Bullet:
    def __init__(self, x, y, speed, color, damage=1, width=6, height=14):
        self.rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        self.speed = speed
        self.color = color
        self.damage = damage

    def update(self, dt):
        self.rect.y += round(self.speed * dt)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - 24, HEIGHT - 78, 48, 34)
        self.speed = 430
        self.shot_cooldown = 0
        self.health = 100
        self.invulnerable = 0
        self.effects = {}
        self.laser_ammo = 0

    def update(self, dt, direction):
        self.shot_cooldown = max(0, self.shot_cooldown - dt)
        self.invulnerable = max(0, self.invulnerable - dt)
        for effect in list(self.effects):
            self.effects[effect] -= dt
            if self.effects[effect] <= 0:
                del self.effects[effect]
        self.rect.x += round(direction * self.speed * dt)
        self.rect.clamp_ip(pygame.Rect(16, 0, WIDTH - 32, HEIGHT))

    def shoot(self):
        self.shot_cooldown = 0.11 if "rapid_fire" in self.effects else 0.28
        if self.laser_ammo:
            self.laser_ammo -= 1
            return [Bullet(self.rect.centerx, self.rect.top - 10, -850, YELLOW, 4, 12, 42)]
        if "double_shot" in self.effects:
            return [
                Bullet(self.rect.centerx - 12, self.rect.top, -570, CYAN),
                Bullet(self.rect.centerx + 12, self.rect.top, -570, CYAN),
            ]
        return [Bullet(self.rect.centerx, self.rect.top, -570, CYAN)]


class Enemy:
    TYPES = {
        "basic": {"health": 1, "speed": 1.0, "points": 10, "color": (120, 245, 130)},
        "fast": {"health": 1, "speed": 1.65, "points": 20, "color": (70, 235, 225)},
        "tank": {"health": 4, "speed": 0.65, "points": 35, "color": (255, 220, 100)},
        "elite": {"health": 2, "speed": 1.15, "points": 50, "color": (255, 105, 150)},
    }

    def __init__(self, x, y, row, column, kind="basic", wave=1):
        stats = self.TYPES[kind]
        self.rect = pygame.Rect(x, y, 32, 32)
        self.row = row
        self.column = column
        self.kind = kind
        self.health = stats["health"] + int(kind == "tank" and wave >= 6)
        self.max_health = self.health
        self.speed = stats["speed"]
        self.points = stats["points"]
        self.color = stats["color"]
        self.alive = True
        self.animation_frame = 0
        self.animation_timer = random.random() * 0.4
        self.wiggle_phase = random.random() * 6.28

    def animate(self, dt):
        self.animation_timer += dt
        frame_duration = 0.16 if self.kind == "fast" else 0.36 if self.kind == "tank" else 0.24
        if self.animation_timer >= frame_duration:
            self.animation_timer = 0
            self.animation_frame = 1 - self.animation_frame


def create_invaders(wave):
    rows = min(5 + (wave - 1) // 3, 7)
    columns = min(8 + wave // 2, 11)
    formation_width = columns * 56
    left = (WIDTH - formation_width) // 2
    enemies = []
    for row in range(rows):
        for column in range(columns):
            kind = "basic"
            if wave >= 2 and (column + row + wave) % 7 == 0:
                kind = "fast"
            if wave >= 3 and row == 0 and column % 3 == 0:
                kind = "tank"
            if wave >= 4 and row == rows - 1 and column % 4 == 1:
                kind = "elite"
            enemies.append(
                Enemy(left + column * 56, 95 + row * 46, row, column, kind, wave)
            )
    return enemies


def create_barriers():
    pattern = (
        "..#####..",
        ".#######.",
        "#########",
        "#########",
        "###...###",
        "##.....##",
    )
    blocks = []
    block_size = 9
    for center_x in (190, 450, 710):
        left = center_x - len(pattern[0]) * block_size // 2
        for row, line in enumerate(pattern):
            for column, pixel in enumerate(line):
                if pixel == "#":
                    blocks.append(
                        pygame.Rect(
                            left + column * block_size,
                            525 + row * block_size,
                            block_size - 1,
                            block_size - 1,
                        )
                    )
    return blocks


class PowerUp:
    TYPES = ("rapid_fire", "double_shot", "shield", "health", "laser")

    def __init__(self, x, y, kind=None):
        self.kind = kind or random.choice(self.TYPES)
        self.rect = pygame.Rect(x - 11, y - 11, 22, 22)
        self.speed = 125
        self.phase = random.random() * 6.28

    def update(self, dt):
        self.rect.y += round(self.speed * dt)
        self.phase += dt * 5


class Explosion:
    def __init__(self, x, y, size=34):
        self.x = x
        self.y = y
        self.size = size
        self.timer = 0
        self.duration = 0.48

    def update(self, dt):
        self.timer += dt


class Boss:
    def __init__(self, wave):
        self.rect = pygame.Rect(WIDTH // 2 - 90, 85, 180, 90)
        self.max_health = 180 + wave * 12
        self.health = self.max_health
        self.wave = wave
        self.direction = 1
        self.attack_timer = 0.8
        self.animation_timer = 0
        self.animation_frame = 0
        self.phase = 1
        self.age = 0

    def update(self, dt):
        self.age += dt
        self.rect.x += round(self.direction * (130 + self.phase * 35) * dt)
        if self.rect.left < 25 or self.rect.right > WIDTH - 25:
            self.direction *= -1
        self.animation_timer += dt
        if self.animation_timer >= 0.2:
            self.animation_timer = 0
            self.animation_frame = 1 - self.animation_frame
        self.phase = 1 if self.health > self.max_health * 0.6 else 2
        if self.health <= self.max_health * 0.25:
            self.phase = 3


class GameModel:
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    WAVE_COMPLETED = "wave_completed"
    BOSS_BATTLE = "boss_battle"
    GAME_OVER = "game_over"
    VICTORY = "victory"
    SETTINGS = "settings"
    HOW_TO_PLAY = "how_to_play"
    HIGH_SCORES = "high_scores"

    MENU_ITEMS = ("How to Play", "Settings", "High Scores", "Start Game", "Exit Game")
    SCORE_FILE = Path(__file__).with_name("high_scores.json")

    def __init__(self):
        self.state = self.MENU
        self.wave = 1
        self.score = 0
        self.lives = 3
        self.menu_index = 3
        self.settings_index = 0
        self.music_volume = 0.5
        self.sfx_volume = 0.7
        self.player_name = ""
        self.name_editing = False
        self.score_saved = False
        self.high_scores = self._load_scores()
        self.transition_timer = 0
        self.transition_duration = 0.32
        self.elapsed = 0
        self.combo = 0
        self.combo_timer = 0
        self.multiplier = 1
        self.sound_events = []
        self._reset_round()

    @property
    def high_score(self):
        return max((entry["score"] for entry in self.high_scores), default=0)

    @property
    def transition_alpha(self):
        return round(150 * max(0, self.transition_timer) / self.transition_duration)

    def _load_scores(self):
        try:
            with self.SCORE_FILE.open(encoding="utf-8") as score_file:
                records = json.load(score_file)
        except FileNotFoundError:
            return []
        if not isinstance(records, list):
            raise ValueError(f"High score file must contain a JSON list: {self.SCORE_FILE}")
        valid_records = []
        for record in records:
            if (
                isinstance(record, dict)
                and isinstance(record.get("name"), str)
                and isinstance(record.get("score"), int)
            ):
                valid_records.append({"name": record["name"][:12], "score": record["score"]})
        return sorted(valid_records, key=lambda record: record["score"], reverse=True)[:10]

    def save_score(self):
        name = self.player_name.strip()[:12] or "PILOT"
        self.high_scores.append({"name": name, "score": self.score})
        self.high_scores.sort(key=lambda record: record["score"], reverse=True)
        self.high_scores = self.high_scores[:10]
        with self.SCORE_FILE.open("w", encoding="utf-8") as score_file:
            json.dump(self.high_scores, score_file, indent=2)
        self.score_saved = True

    def _set_state(self, state):
        if self.state != state:
            self.state = state
            self.transition_timer = self.transition_duration

    def _reset_round(self):
        self.player = Player()
        self.invaders = create_invaders(self.wave)
        self.player_bullets = []
        self.enemy_bullets = []
        self.powerups = []
        self.explosions = []
        self.barrier_blocks = create_barriers()
        self.boss = None
        self.invader_direction = 1
        self.invader_step_timer = 0
        self.enemy_shot_timer = 1.0
        self.animation_frame = 0

    def start(self):
        self.score = 0
        self.lives = 3
        self.wave = 1
        self.combo = 0
        self.combo_timer = 0
        self.multiplier = 1
        self.score_saved = False
        self.player_name = ""
        self._reset_round()
        self._set_state(self.PLAYING)

    def toggle_pause(self):
        if self.state in (self.PLAYING, self.BOSS_BATTLE):
            self.paused_from = self.state
            self._set_state(self.PAUSED)
        elif self.state == self.PAUSED:
            self._set_state(getattr(self, "paused_from", self.PLAYING))

    def activate_menu_item(self):
        item = self.MENU_ITEMS[self.menu_index]
        if item == "How to Play":
            self._set_state(self.HOW_TO_PLAY)
        elif item == "Settings":
            self._set_state(self.SETTINGS)
        elif item == "High Scores":
            self._set_state(self.HIGH_SCORES)
        elif item == "Start Game":
            self.start()
        elif item == "Exit Game":
            return False
        return True

    def move_menu(self, direction):
        self.menu_index = (self.menu_index + direction) % len(self.MENU_ITEMS)

    def change_setting(self, direction):
        if self.settings_index == 0:
            self.music_volume = min(1.0, max(0.0, self.music_volume + direction * 0.1))
        else:
            self.sfx_volume = min(1.0, max(0.0, self.sfx_volume + direction * 0.1))

    def add_player_name(self, text):
        self.player_name = (self.player_name + "".join(c for c in text if c.isalnum() or c in " _-"))[:12]

    def _game_over(self):
        self._set_state(self.GAME_OVER)
        self.name_editing = True
        self.score_saved = False

    def _move_invaders(self, dt):
        alive = [enemy for enemy in self.invaders if enemy.alive]
        if not alive:
            return
        self.invader_step_timer += dt
        base_delay = max(0.075, 0.5 - (self.wave - 1) * 0.035)
        if self.invader_step_timer < base_delay:
            return
        self.invader_step_timer -= base_delay
        movement = self.invader_direction * (12 + self.wave)
        next_left = min(enemy.rect.left + movement * enemy.speed for enemy in alive)
        next_right = max(enemy.rect.right + movement * enemy.speed for enemy in alive)
        if next_left < 24 or next_right > WIDTH - 24:
            self.invader_direction *= -1
            for enemy in alive:
                enemy.rect.y += 18 + self.wave
        else:
            for enemy in alive:
                enemy.rect.x += round(movement * enemy.speed)
                if enemy.kind == "fast":
                    enemy.wiggle_phase += dt * 8
        if any(enemy.rect.bottom >= self.player.rect.top for enemy in alive):
            self._game_over()

    def _fire_enemy_bullet(self):
        alive = [enemy for enemy in self.invaders if enemy.alive]
        if alive:
            shooter = random.choice(alive)
            speed = 300 + self.wave * 16
            color = PINK
            if shooter.kind == "elite":
                speed += 90
                color = YELLOW
            self.enemy_bullets.append(
                Bullet(shooter.rect.centerx, shooter.rect.bottom, speed, color, 1, 7, 16)
            )
        self.enemy_shot_timer = random.uniform(
            max(0.28, 1.25 - self.wave * 0.055),
            max(0.45, 1.8 - self.wave * 0.065),
        )

    def _fire_boss_pattern(self):
        if self.boss is None:
            return
        boss = self.boss
        center = boss.rect.centerx
        speed = 320 + boss.phase * 65
        if boss.phase == 1:
            self.enemy_bullets.append(
                Bullet(center, boss.rect.bottom, speed, PINK, 1, 12, 20)
            )
        else:
            spread = (-1, 0, 1) if boss.phase == 2 else (-2, -1, 0, 1, 2)
            for direction in spread:
                bullet = Bullet(center + direction * 24, boss.rect.bottom, speed, YELLOW, 1, 9, 18)
                bullet.horizontal_speed = direction * (75 + boss.phase * 20)
                self.enemy_bullets.append(bullet)
        boss.attack_timer = max(0.32, 0.95 - boss.phase * 0.18)

    def _remove_bullet_on_barrier(self, bullet):
        for block in self.barrier_blocks:
            if bullet.rect.colliderect(block):
                self.barrier_blocks.remove(block)
                return True
        return False

    def _apply_powerup(self, powerup):
        effects = {
            "rapid_fire": "rapid_fire",
            "double_shot": "double_shot",
            "shield": "shield",
        }
        if powerup.kind in effects:
            self.player.effects[effects[powerup.kind]] = 10
        elif powerup.kind == "health":
            self.lives = min(5, self.lives + 1)
            self.player.health = 100
        elif powerup.kind == "laser":
            self.player.laser_ammo += 3
        self.sound_events.append("powerup")

    def _damage_player(self, damage=34):
        if self.player.invulnerable > 0 or "shield" in self.player.effects:
            return
        self.player.health -= damage
        self.player.invulnerable = 0.55
        if self.player.health <= 0:
            self.lives -= 1
            if self.lives <= 0:
                self._game_over()
            else:
                self.player.health = 100

    def _destroy_enemy(self, enemy):
        enemy.alive = False
        self.explosions.append(Explosion(*enemy.rect.center))
        self.combo += 1
        self.combo_timer = 2.2
        self.multiplier = min(5, 1 + self.combo // 4)
        self.score += enemy.points * self.multiplier
        self.sound_events.append("explosion")
        if random.random() < 0.08:
            self.powerups.append(PowerUp(enemy.rect.centerx, enemy.rect.centery))

    def _complete_wave(self):
        if self.wave % 5 == 0 and self.boss is None:
            self.boss = Boss(self.wave)
            self.enemy_bullets.clear()
            self.sound_events.append("boss")
            self._set_state(self.BOSS_BATTLE)
            return
        self._advance_wave()

    def _advance_wave(self):
        if self.wave >= 10:
            self._set_state(self.VICTORY)
            self.name_editing = True
            self.score_saved = False
            return
        self.wave += 1
        self._reset_round()
        self._set_state(self.WAVE_COMPLETED)
        self.wave_transition_timer = 1.8

    def _update_boss(self, dt):
        self.boss.update(dt)
        self.boss.attack_timer -= dt
        if self.boss.attack_timer <= 0:
            self._fire_boss_pattern()
        for bullet in self.player_bullets[:]:
            bullet.update(dt)
            if self._remove_bullet_on_barrier(bullet):
                self.player_bullets.remove(bullet)
            elif bullet.rect.colliderect(self.boss.rect):
                self.boss.health -= bullet.damage
                self.player_bullets.remove(bullet)
            elif bullet.rect.bottom < 0:
                self.player_bullets.remove(bullet)
        if self.boss.health <= 0:
            boss_center = self.boss.rect.center
            self.score += 1000 * self.wave
            self.sound_events.append("explosion")
            self.boss = None
            self._advance_wave()
            self.explosions.append(Explosion(*boss_center, size=150))

    def _update_bullets_and_enemies(self, dt):
        for bullet in self.player_bullets[:]:
            bullet.update(dt)
            hit = False
            for enemy in self.invaders:
                if enemy.alive and bullet.rect.colliderect(enemy.rect):
                    enemy.health -= bullet.damage
                    hit = True
                    if enemy.health <= 0:
                        self._destroy_enemy(enemy)
                    break
            if not hit:
                hit = self._remove_bullet_on_barrier(bullet)
            if hit or bullet.rect.bottom < 0:
                self.player_bullets.remove(bullet)

        for bullet in self.enemy_bullets[:]:
            bullet.update(dt)
            if hasattr(bullet, "horizontal_speed"):
                bullet.rect.x += round(bullet.horizontal_speed * dt)
            hit = self._remove_bullet_on_barrier(bullet)
            if not hit and bullet.rect.colliderect(self.player.rect):
                self._damage_player()
                hit = True
            if hit or bullet.rect.top > HEIGHT:
                self.enemy_bullets.remove(bullet)

        for powerup in self.powerups[:]:
            powerup.update(dt)
            if powerup.rect.colliderect(self.player.rect):
                self._apply_powerup(powerup)
                self.powerups.remove(powerup)
            elif powerup.rect.top > HEIGHT:
                self.powerups.remove(powerup)

    def update(self, dt, move_direction=0, shooting=False):
        self.elapsed += dt
        self.transition_timer = max(0, self.transition_timer - dt)
        for explosion in self.explosions[:]:
            explosion.update(dt)
            if explosion.timer >= explosion.duration:
                self.explosions.remove(explosion)
        self.sound_events.clear()
        self.combo_timer = max(0, self.combo_timer - dt)
        if self.combo_timer == 0:
            self.combo = 0
            self.multiplier = 1
        if self.state == self.WAVE_COMPLETED:
            self.wave_transition_timer -= dt
            if self.wave_transition_timer <= 0:
                self._set_state(self.PLAYING)
            return
        if self.state not in (self.PLAYING, self.BOSS_BATTLE):
            return

        self.player.update(dt, move_direction)
        if shooting and self.player.shot_cooldown <= 0:
            self.player_bullets.extend(self.player.shoot())
            self.sound_events.append("shoot")

        self.animation_frame = int(self.elapsed * 3) % 2
        for enemy in self.invaders:
            if enemy.alive:
                enemy.animate(dt)
        if self.state == self.BOSS_BATTLE:
            self._update_boss(dt)
        else:
            self._move_invaders(dt)
            self.enemy_shot_timer -= dt
            if self.enemy_shot_timer <= 0:
                self._fire_enemy_bullet()
            if not any(enemy.alive for enemy in self.invaders):
                self._complete_wave()
        if self.state in (self.PLAYING, self.BOSS_BATTLE):
            self._update_bullets_and_enemies(dt)
