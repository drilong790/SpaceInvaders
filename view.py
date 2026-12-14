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
        self.small_font = pygame.font.Font(None, 30)
        self.large_font = pygame.font.Font(None, 76)
        self.title_font = pygame.font.Font(None, 44)
        self.stars = [
            (random.randrange(WIDTH), random.randrange(HEIGHT), random.choice((1, 1, 2)))
            for _ in range(90)
        ]

    def _draw_centered(self, text, font, color, y):
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=(WIDTH // 2, y)))

    def _draw_player(self, player):
        x, y = player.rect.centerx, player.rect.centery
        points = [
            (x, y - 20),
            (x - 24, y + 15),
            (x - 12, y + 11),
            (x - 7, y + 17),
            (x + 7, y + 17),
            (x + 12, y + 11),
            (x + 24, y + 15),
        ]
        pygame.draw.polygon(self.screen, CYAN, points)
        pygame.draw.rect(self.screen, WHITE, (x - 4, y - 3, 8, 9))

    def _draw_invader(self, invader, animation_frame):
        color = (GREEN, PINK, YELLOW)[invader.row % 3]
        pixel_size = 4
        for row, line in enumerate(ALIEN_FRAMES[animation_frame]):
            for column, pixel in enumerate(line):
                if pixel == "1":
                    rect = pygame.Rect(
                        invader.rect.x + column * pixel_size,
                        invader.rect.y + row * pixel_size,
                        pixel_size - 1,
                        pixel_size - 1,
                    )
                    pygame.draw.rect(self.screen, color, rect)

    def _draw_hud(self, model):
        pygame.draw.line(self.screen, (40, 65, 92), (0, HEIGHT - 28), (WIDTH, HEIGHT - 28), 1)
        self.screen.blit(
            self.small_font.render(f"SCORE  {model.score:05}", True, WHITE), (24, 20)
        )
        self.screen.blit(
            self.small_font.render(f"WAVE  {model.wave}", True, CYAN), (WIDTH // 2 - 55, 20)
        )
        self.screen.blit(
            self.small_font.render(f"LIVES  {model.lives}", True, WHITE), (WIDTH - 130, 20)
        )

    def draw(self, model):
        self.screen.fill(BACKGROUND)
        for x, y, size in self.stars:
            pygame.draw.circle(self.screen, (95, 115, 150), (x, y), size)

        if model.state in (GameModel.PLAYING, GameModel.PAUSED, GameModel.GAME_OVER):
            for block in model.barrier_blocks:
                pygame.draw.rect(self.screen, GREEN, block)
            for invader in model.invaders:
                if invader.alive:
                    self._draw_invader(invader, model.animation_frame)
            for bullet in model.player_bullets + model.enemy_bullets:
                pygame.draw.rect(self.screen, bullet.color, bullet.rect, border_radius=3)
            self._draw_player(model.player)
            self._draw_hud(model)

        if model.state == GameModel.MENU:
            self._draw_centered("SPACE INVADERS", self.large_font, CYAN, 250)
            self._draw_centered(
                "Defend the planet from the incoming fleet", self.small_font, WHITE, 315
            )
            self._draw_centered("Press ENTER or SPACE to start", self.title_font, GREEN, 405)
            self._draw_centered(
                "Move: A / D or arrow keys    Shoot: SPACE    Pause: P",
                self.small_font,
                WHITE,
                475,
            )
        elif model.state == GameModel.PAUSED:
            self._draw_centered("PAUSED", self.large_font, YELLOW, HEIGHT // 2 - 10)
            self._draw_centered("Press P to continue", self.small_font, WHITE, HEIGHT // 2 + 42)
        elif model.state == GameModel.GAME_OVER:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((3, 6, 18, 190))
            self.screen.blit(overlay, (0, 0))
            self._draw_centered("GAME OVER", self.large_font, PINK, HEIGHT // 2 - 55)
            self._draw_centered(
                f"Final score: {model.score}", self.title_font, WHITE, HEIGHT // 2 + 5
            )
            self._draw_centered("Press R to play again", self.small_font, CYAN, HEIGHT // 2 + 58)
