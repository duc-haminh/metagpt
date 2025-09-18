import pygame
from config import Config
from game import Game
from assets import load_assets

def main():
    pygame.init()
    pygame.display.set_caption("Flappy Bird")
    
    screen = pygame.display.set_mode((Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    assets = load_assets()
    
    game = Game(screen, assets, clock)
    game.run()

if __name__ == "__main__":
    main()