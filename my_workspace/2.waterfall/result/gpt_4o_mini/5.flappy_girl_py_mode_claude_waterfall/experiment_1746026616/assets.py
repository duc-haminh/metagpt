import pygame

class Assets:
    bird_image = None
    pipe_image = None

    @staticmethod
    def load_assets():
        Assets.bird_image = pygame.image.load("assets/bird.png").convert_alpha()
        Assets.pipe_image = pygame.image.load("assets/pipe.png").convert_alpha()