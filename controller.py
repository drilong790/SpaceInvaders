import pygame

from model import GameModel
from settings import FPS
from view import GameView


class GameController:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.clock = pygame.time.Clock()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                return False
            if self.model.state == GameModel.MENU and event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):
                self.model.start()
            elif self.model.state == GameModel.GAME_OVER and event.key == pygame.K_r:
                self.model.start()
            elif event.key == pygame.K_p:
                self.model.toggle_pause()
        return True

    def _read_input(self):
        keys = pygame.key.get_pressed()
        move_direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        return move_direction, keys[pygame.K_SPACE]

    def run(self):
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            running = self._handle_events()
            move_direction, shooting = self._read_input()
            self.model.update(dt, move_direction, shooting)
            self.view.draw(self.model)
            pygame.display.flip()
