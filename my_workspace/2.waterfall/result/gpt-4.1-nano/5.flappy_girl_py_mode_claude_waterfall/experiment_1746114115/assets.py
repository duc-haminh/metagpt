import pygame
import os

class Assets:
    def __init__(self):
        self.load_images()
        self.load_sounds()

    def load_images(self):
        self.background = pygame.image.load(os.path.join('assets', 'background.png')).convert()
        self.ground = pygame.image.load(os.path.join('assets', 'ground.png')).convert()
        self.bird_image = pygame.image.load(os.path.join('assets', 'bird.png')).convert_alpha()
        self.pipe_image = pygame.image.load(os.path.join('assets', 'pipe.png')).convert_alpha()

    def load_sounds(self):
        self.sound_system = SoundSystem()
        self.flap_sound = pygame.mixer.Sound(os.path.join('assets', 'flap.wav'))
        self.score_sound = pygame.mixer.Sound(os.path.join('assets', 'score.wav'))
        self.game_over_sound = pygame.mixer.Sound(os.path.join('assets', 'game_over.wav'))

class SoundSystem:
    def __init__(self):
        pass

    def play_flap(self):
        pygame.mixer.Sound.play(Assets().flap_sound)

    def play_score(self):
        pygame.mixer.Sound.play(Assets().score_sound)

    def play_game_over(self):
        pygame.mixer.Sound.play(Assets().game_over_sound)