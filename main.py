import pygame

from audio import GameAudio
from controller import GameController
from model import GameModel
from settings import HEIGHT, WIDTH
from view import GameView


def main():
    pygame.init()
    pygame.display.set_caption("Space Invaders")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    model = GameModel()
    view = GameView(screen)
    audio = GameAudio()
    controller = GameController(model, view, audio)

    try:
        controller.run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
