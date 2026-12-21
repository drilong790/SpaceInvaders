import math
import random

import pygame

from model import GameModel
from settings import (
    ALIEN_FRAMES,
    BACKGROUND,
    CYAN,
    GREEN,
    HEIGHT,
    PINK,
    WHITE,
    WIDTH,
    YELLOW,
)


class GameView:
    def __init__(self, screen):
        self.screen = screen
        self.small_font = pygame.font.Font(None, 27)
        self.body_font = pygame.font.Font(None, 32)
        self.title_font = pygame.font.Font(None, 48)
        self.large_font = pygame.font.Font(None, 78)
        self.stars = [
            [random.randrange(WIDTH), random.randrange(HEIGHT), random.choice((1, 1, 2)), random.randrange(18, 60)]
            for _ in range(110)
        ]
        self.last_elapsed = 0

    def _text(self, text, font, color, position, centered=False):
        surface = font.render(text, True, color)
        rect = surface.get_rect()
        if centered:
            rect.center = position
        else:
            rect.topleft = position
        self.screen.blit(surface, rect)
        return rect

    def _draw_background(self, model):
        self.screen.fill(BACKGROUND)
        dt = max(0, min(0.05, model.elapsed - self.last_elapsed))
        self.last_elapsed = model.elapsed
        for star in self.stars:
            star[1] = (star[1] + star[3] * dt) % HEIGHT
            pulse = 0.65 + 0.35 * math.sin(model.elapsed * 2 + star[0])
            shade = round(95 + 95 * pulse)
            pygame.draw.circle(
                self.screen,
                (shade // 2, min(220, shade // 2 + 20), shade),
                (star[0], round(star[1])),
                star[2],
            )
        for offset in range(3):
            y = int((model.elapsed * (14 + offset * 8) + offset * 245) % HEIGHT)
            pygame.draw.line(self.screen, (16, 29, 54), (0, y), (WIDTH, y), 1)

    def _draw_player(self, player, elapsed):
        if player.invulnerable > 0 and int(elapsed * 18) % 2:
            return
        x, y = player.rect.centerx, player.rect.centery
        if "shield" in player.effects:
            pygame.draw.circle(self.screen, (65, 160, 230), (x, y), 32, 2)
        pygame.draw.polygon(
            self.screen,
            CYAN,
            [
                (x, y - 20),
                (x - 24, y + 15),
                (x - 12, y + 11),
                (x - 7, y + 17),
                (x + 7, y + 17),
                (x + 12, y + 11),
                (x + 24, y + 15),
            ],
        )
        pygame.draw.rect(self.screen, WHITE, (x - 4, y - 3, 8, 9))
        flame = 8 + int(5 * math.sin(elapsed * 22))
        pygame.draw.polygon(
            self.screen, (255, 145, 75), [(x - 7, y + 15), (x, y + 15 + flame), (x + 7, y + 15)]
        )

    def _draw_enemy(self, enemy):
        color = enemy.color
        if enemy.kind == "tank":
            pygame.draw.rect(self.screen, (100, 71, 23), enemy.rect.inflate(6, 6), border_radius=5)
        if enemy.kind == "elite":
            pygame.draw.circle(self.screen, (110, 30, 70), enemy.rect.center, 21, 2)
        if enemy.kind == "sniper":
            pygame.draw.circle(self.screen, (115, 70, 170), enemy.rect.center, 20, 2)
        if enemy.kind == "fast":
            pygame.draw.polygon(
                self.screen,
                (45, 155, 175),
                [(enemy.rect.left, enemy.rect.centery), (enemy.rect.left - 7, enemy.rect.top + 5), (enemy.rect.left - 4, enemy.rect.bottom - 4)],
            )
        frame = ALIEN_FRAMES[enemy.animation_frame]
        for row, line in enumerate(frame):
            for column, pixel in enumerate(line):
                if pixel == "1":
                    rect = pygame.Rect(
                        enemy.rect.x + column * 4,
                        enemy.rect.y + row * 4,
                        3,
                        3,
                    )
                    pygame.draw.rect(self.screen, color, rect)
        if enemy.health > 1:
            pygame.draw.rect(self.screen, (55, 55, 70), (enemy.rect.x, enemy.rect.y - 5, 32, 3))
            pygame.draw.rect(
                self.screen,
                YELLOW,
                (enemy.rect.x, enemy.rect.y - 5, round(32 * enemy.health / enemy.max_health), 3),
            )

    def _draw_boss(self, boss, flash=0):
        x, y, width, height = boss.rect
        color = (190, 55, 110) if boss.phase == 3 else (135, 65, 190) if boss.phase == 2 else (95, 85, 200)
        if flash > 0:
            color = (255, 245, 190)
        pulse = int(10 * math.sin(boss.age * 8))
        points = [
            (x + width // 2, y - 8 - pulse),
            (x + width, y + 22),
            (x + width - 18, y + height - 12),
            (x + width // 2, y + height),
            (x + 18, y + height - 12),
            (x, y + 22),
        ]
        pygame.draw.polygon(self.screen, (65, 28, 100), points)
        pygame.draw.polygon(self.screen, color, points, 4)
        pygame.draw.polygon(
            self.screen, (245, 90, 155), [(x + 26, y + 31), (x + width - 26, y + 31), (x + width // 2, y + 65)]
        )
        for eye_x in (x + 44, x + width - 44):
            pygame.draw.circle(self.screen, YELLOW, (eye_x, y + 39), 8 + boss.animation_frame * 2)
        bar = pygame.Rect(WIDTH // 2 - 210, 34, 420, 14)
        pygame.draw.rect(self.screen, (65, 35, 57), bar, border_radius=6)
        fill_width = round(bar.width * max(0, boss.health) / boss.max_health)
        if fill_width:
            pygame.draw.rect(self.screen, PINK, (bar.x, bar.y, fill_width, bar.height), border_radius=6)
        pygame.draw.rect(self.screen, WHITE, bar, 1, border_radius=6)
        self._text(f"ALIEN COMMANDER  /  PHASE {boss.phase}", self.small_font, WHITE, (WIDTH // 2, 20), True)

    def _draw_hud(self, model):
        pygame.draw.line(self.screen, (40, 65, 92), (0, HEIGHT - 28), (WIDTH, HEIGHT - 28), 1)
        self._text(f"SCORE  {model.score:06}", self.small_font, WHITE, (24, 17))
        self._text(f"BEST  {model.high_score:06}", self.small_font, (150, 177, 205), (24, 43))
        self._text(f"WAVE  {model.wave:02}/10", self.small_font, CYAN, (WIDTH // 2, 24), True)
        self._text(f"LIVES  {model.lives}", self.small_font, WHITE, (WIDTH - 126, 17))
        health_box = pygame.Rect(WIDTH - 170, 45, 145, 11)
        pygame.draw.rect(self.screen, (55, 42, 60), health_box, border_radius=5)
        health_color = GREEN if model.player.health > 35 else PINK
        if model.player.health > 0:
            pygame.draw.rect(
                self.screen,
                health_color,
                (
                    health_box.x,
                    health_box.y,
                    round(health_box.width * model.player.health / model.player.max_health),
                    health_box.height,
                ),
                border_radius=5,
            )
        self._text("HULL", self.small_font, WHITE, (WIDTH - 215, 42))
        self._text(
            f"UPG  W{model.upgrade_levels['weapon']}  E{model.upgrade_levels['engine']}  H{model.upgrade_levels['hull']}",
            self.small_font,
            (160, 190, 220),
            (24, 66),
        )
        active = []
        labels = {
            "rapid_fire": "RAPID",
            "double_shot": "DOUBLE",
            "shield": "SHIELD",
        }
        active.extend(f"{labels[name]} {duration:.0f}s" for name, duration in model.player.effects.items())
        if model.player.laser_ammo:
            active.append(f"LASER x{model.player.laser_ammo}")
        if active:
            self._text("   ".join(active), self.small_font, YELLOW, (WIDTH // 2, 55), True)
        if model.combo >= 2:
            self._text(f"COMBO x{model.multiplier}", self.small_font, YELLOW, (WIDTH // 2, HEIGHT - 50), True)

    def _draw_game(self, model):
        if model.damage_flash > 0:
            flash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 55, 95, round(120 * model.damage_flash / 0.18)))
            self.screen.blit(flash, (0, 0))
        for block in model.barrier_blocks:
            pygame.draw.rect(self.screen, GREEN, block)
        for explosion in model.explosions:
            progress = min(1, explosion.timer / explosion.duration)
            radius = max(2, round(explosion.size * progress))
            intensity = round(255 * (1 - progress))
            color = (255, max(55, intensity // 2), max(35, intensity // 3))
            for ring in range(3):
                ring_radius = max(2, radius - ring * 7)
                pygame.draw.circle(self.screen, color, (explosion.x, explosion.y), ring_radius, 2)
        for enemy in model.invaders:
            if enemy.alive:
                self._draw_enemy(enemy)
        for powerup in model.powerups:
            color, symbol = {
                "rapid_fire": (CYAN, "R"),
                "double_shot": (GREEN, "2"),
                "shield": (YELLOW, "S"),
                "health": (PINK, "+"),
                "laser": (WHITE, "L"),
            }[powerup.kind]
            glow = 2 + round(2 * (1 + math.sin(powerup.phase)))
            pygame.draw.circle(self.screen, color, powerup.rect.center, 13 + glow, 1)
            pygame.draw.circle(self.screen, color, powerup.rect.center, 10)
            self._text(symbol, self.small_font, BACKGROUND, powerup.rect.center, True)
        for particle in model.particles:
            progress = min(1, particle.timer / particle.duration)
            size = max(1, round(particle.size * (1 - progress)))
            pygame.draw.rect(
                self.screen,
                particle.color,
                (round(particle.x), round(particle.y), size, size),
            )
        for bullet in model.player_bullets + model.enemy_bullets:
            pygame.draw.rect(self.screen, bullet.color, bullet.rect, border_radius=4)
            if bullet.speed < 0 and bullet.rect.height > 20:
                pygame.draw.rect(self.screen, (255, 255, 190), bullet.rect, 2, border_radius=4)
        if model.boss:
            self._draw_boss(model.boss, model.boss_flash)
        self._draw_player(model.player, model.elapsed)
        self._draw_hud(model)

    def _draw_menu(self, model):
        self._text("SPACE", self.large_font, CYAN, (WIDTH // 2, 155), True)
        self._text("INVADERS", self.large_font, WHITE, (WIDTH // 2, 220), True)
        self._text("DEFEND THE PLANET  •  SURVIVE THE WAVES", self.small_font, (155, 181, 215), (WIDTH // 2, 274), True)
        for index, item in enumerate(GameModel.MENU_ITEMS):
            y = 347 + index * 52
            selected = index == model.menu_index
            color = CYAN if selected else WHITE
            rect = pygame.Rect(WIDTH // 2 - 160, y - 21, 320, 42)
            if selected:
                pygame.draw.rect(self.screen, (15, 47, 70), rect, border_radius=8)
                pygame.draw.rect(self.screen, (45, 135, 155), rect, 1, border_radius=8)
                self._text("›", self.body_font, CYAN, (rect.x + 24, y), True)
            self._text(item, self.body_font, color, (WIDTH // 2, y), True)
        self._text("↑ / ↓ SELECT     ENTER CONFIRM", self.small_font, (150, 170, 195), (WIDTH // 2, 628), True)

    def _draw_settings(self, model):
        self._text("SETTINGS", self.large_font, CYAN, (WIDTH // 2, 165), True)
        settings = (
            ("Music volume", model.music_volume),
            ("Sound effects", model.sfx_volume),
        )
        for index, (label, volume) in enumerate(settings):
            y = 300 + index * 95
            color = YELLOW if model.settings_index == index else WHITE
            self._text(label, self.body_font, color, (WIDTH // 2 - 210, y), True)
            bar = pygame.Rect(WIDTH // 2 - 90, y + 30, 260, 16)
            pygame.draw.rect(self.screen, (47, 60, 82), bar, border_radius=8)
            if volume:
                pygame.draw.rect(
                    self.screen, CYAN, (bar.x, bar.y, round(bar.width * volume), bar.height), border_radius=8
                )
            self._text(f"{round(volume * 100)}%", self.small_font, WHITE, (bar.right + 18, y + 24))
        self._text("↑ / ↓ CHOOSE     ← / → ADJUST     ESC BACK", self.small_font, (150, 170, 195), (WIDTH // 2, 570), True)

    def _draw_leaderboard(self, model):
        self._text("HIGH SCORES", self.large_font, CYAN, (WIDTH // 2, 145), True)
        if not model.high_scores:
            self._text("No records yet. Be the first pilot!", self.body_font, WHITE, (WIDTH // 2, 310), True)
        for index, record in enumerate(model.high_scores):
            y = 225 + index * 34
            color = YELLOW if index == 0 else WHITE
            self._text(f"{index + 1:02}.  {record['name']}", self.small_font, color, (WIDTH // 2 - 160, y))
            self._text(f"{record['score']:06}", self.small_font, color, (WIDTH // 2 + 120, y))
        self._text("ESC / ENTER BACK", self.small_font, (150, 170, 195), (WIDTH // 2, 620), True)

    def _draw_how_to_play(self):
        self._text("HOW TO PLAY", self.large_font, CYAN, (WIDTH // 2, 130), True)
        lines = (
            "Move: A / D or LEFT / RIGHT",
            "Fire: SPACE       Pause / resume: ESC or P",
            "Destroy formations, dodge enemy fire, and protect your hull.",
            "Collect power-ups: rapid fire, double shot, shield, health, laser.",
            "Build combos for up to a x5 score multiplier.",
            "Every fifth wave ends with an alien commander boss.",
            "Defeat the wave 10 boss to win.",
            "Choose a permanent ship upgrade between waves.",
        )
        for index, line in enumerate(lines):
            self._text(line, self.body_font if index < 2 else self.small_font, WHITE, (WIDTH // 2, 250 + index * 48), True)
        self._text("ESC / ENTER BACK", self.small_font, (150, 170, 195), (WIDTH // 2, 620), True)

    def _draw_upgrades(self, model):
        self._text("SHIP UPGRADE", self.large_font, CYAN, (WIDTH // 2, 145), True)
        self._text(
            f"WAVE {model.wave} INCOMING  •  CHOOSE ONE PERMANENT UPGRADE",
            self.small_font,
            WHITE,
            (WIDTH // 2, 205),
            True,
        )
        upgrades = (
            ("weapon", "PULSE CANNON", "Shoot faster", CYAN),
            ("engine", "ION ENGINE", "Move faster", GREEN),
            ("hull", "REINFORCED HULL", "Increase max health", PINK),
        )
        card_width, card_height, gap = 240, 230, 22
        left = (WIDTH - (card_width * 3 + gap * 2)) // 2
        for index, (key, title, description, color) in enumerate(upgrades):
            level = model.upgrade_levels[key]
            rect = pygame.Rect(left + index * (card_width + gap), 270, card_width, card_height)
            selected = index == model.upgrade_index
            pygame.draw.rect(self.screen, (15, 30, 53), rect, border_radius=12)
            pygame.draw.rect(self.screen, color if selected else (55, 75, 100), rect, 2, border_radius=12)
            self._text(f"{index + 1}", self.large_font, color, (rect.centerx, rect.y + 48), True)
            self._text(title, self.small_font, WHITE, (rect.centerx, rect.y + 100), True)
            self._text(description, self.small_font, (175, 195, 220), (rect.centerx, rect.y + 135), True)
            level_text = "MAX LEVEL" if level >= 5 else f"LEVEL {level}  →  {level + 1}"
            self._text(level_text, self.small_font, color, (rect.centerx, rect.y + 180), True)
        self._text(
            "PRESS 1 / 2 / 3 OR USE ← / → THEN ENTER",
            self.small_font,
            (150, 170, 195),
            (WIDTH // 2, 570),
            True,
        )

    def _draw_overlay(self, title, subtitle, color):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((3, 6, 18, 195))
        self.screen.blit(overlay, (0, 0))
        self._text(title, self.large_font, color, (WIDTH // 2, HEIGHT // 2 - 35), True)
        self._text(subtitle, self.body_font, WHITE, (WIDTH // 2, HEIGHT // 2 + 25), True)

    def draw(self, model):
        display = self.screen
        if model.screen_shake > 0:
            frame = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            self.screen = frame

        self._draw_background(model)
        if model.state in (
            GameModel.PLAYING,
            GameModel.PAUSED,
            GameModel.GAME_OVER,
            GameModel.WAVE_COMPLETED,
            GameModel.BOSS_BATTLE,
            GameModel.VICTORY,
        ):
            self._draw_game(model)

        if model.state == GameModel.MENU:
            self._draw_menu(model)
        elif model.state == GameModel.SETTINGS:
            self._draw_settings(model)
        elif model.state == GameModel.HIGH_SCORES:
            self._draw_leaderboard(model)
        elif model.state == GameModel.HOW_TO_PLAY:
            self._draw_how_to_play()
        elif model.state == GameModel.PAUSED:
            self._draw_overlay("PAUSED", "ESC / P TO RESUME     ENTER TO MENU", YELLOW)
        elif model.state == GameModel.WAVE_COMPLETED:
            self._draw_overlay(f"WAVE {model.wave - 1} CLEAR", f"GET READY FOR WAVE {model.wave}", CYAN)
        elif model.state == GameModel.UPGRADES:
            self._draw_upgrades(model)
        elif model.state == GameModel.GAME_OVER:
            self._draw_overlay("GAME OVER", f"SCORE {model.score:06}     R RESTART     ENTER SAVE SCORE", PINK)
            prompt = "ENTER NAME: " + (model.player_name or "_")
            self._text(prompt, self.body_font, WHITE, (WIDTH // 2, HEIGHT // 2 + 88), True)
            if model.score_saved:
                self._text("RECORD SAVED  •  ESC FOR MENU", self.small_font, GREEN, (WIDTH // 2, HEIGHT // 2 + 128), True)
        elif model.state == GameModel.VICTORY:
            self._draw_overlay("VICTORY", f"ALL 10 WAVES CLEARED  •  SCORE {model.score:06}", CYAN)
            self._text("ENTER NAME AND SAVE YOUR RECORD", self.body_font, WHITE, (WIDTH // 2, HEIGHT // 2 + 80), True)
            self._text("ENTER SAVE  •  ESC MENU", self.small_font, GREEN, (WIDTH // 2, HEIGHT // 2 + 122), True)
            self._text("NAME: " + (model.player_name or "_"), self.small_font, YELLOW, (WIDTH // 2, HEIGHT // 2 + 155), True)

        if model.transition_alpha:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((2, 4, 14, model.transition_alpha))
            self.screen.blit(overlay, (0, 0))

        if model.screen_shake > 0:
            shake = round(model.screen_shake)
            offset = (
                random.randint(-shake, shake),
                random.randint(-shake, shake),
            )
            display.fill(BACKGROUND)
            display.blit(frame, offset)
            self.screen = display
