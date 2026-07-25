"""
Amir Timur: Conqueror of the World
====================================
A top-down strategy game teaching OOP in Python via Pygame.
Entry point — run this file to start the game.

Requirements:
    pip install pygame pygame-ce  (or just: pip install pygame)
"""

import pygame
import sys
from src.game import Game


def main():
    pygame.init()
    pygame.mixer.init()

    screen = pygame.display.set_mode((1024, 768))
    pygame.display.set_caption("Amir Timur: Conqueror of the World")
    clock = pygame.time.Clock()

    game = Game(screen, clock)
    game.run()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
