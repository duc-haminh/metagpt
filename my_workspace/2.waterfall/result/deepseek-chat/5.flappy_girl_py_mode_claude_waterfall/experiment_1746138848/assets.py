import pygame
import os
from config import ASSETS_DIR

class Assets:
    def __init__(self):
        self.bird_img = None
        self.pipe_img = None
        self.background_img = None
        self.ground_img = None
        self.flap_sound = None
        self.score_sound = None
        self.crash_sound = None
        self.font = None

    def load_assets(self):
        # Load images
        self.bird_img = pygame.image.load(os.path.join(ASSETS_DIR, 'bird.png')).convert_alpha()
        self.pipe_img = pygame.image.load(os.path.join(ASSETS_DIR, 'pipe.png')).convert_alpha()
        self.background_img = pygame.image.load(os.path.join(ASSETS_DIR, 'background.png')).convert()
        self.ground_img = pygame.image.load(os.path.join(ASSETS_DIR, 'ground.png')).convert()

        # Load sounds
        self.flap_sound = pygame.mixer.Sound(os.path.join(ASSETS_DIR, 'flap.wav'))
        self.score_sound = pygame.mixer.Sound(os.path.join(ASSETS_DIR, 'score.wav'))
        self.crash_sound = pygame.mixer.Sound(os.path.join(ASSETS_DIR, 'crash.wav'))

        # Load font
        self.font = pygame.font.Font(os.path.join(ASSETS_DIR, FONT_NAME), 36)