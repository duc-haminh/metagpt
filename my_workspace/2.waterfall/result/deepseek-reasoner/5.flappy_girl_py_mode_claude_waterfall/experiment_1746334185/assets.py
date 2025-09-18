import pygame
from config import Config

def load_assets():
    assets = {
        'bird': [
            pygame.transform.scale(pygame.image.load(Config.BIRD_SPRITES[0]), 
                (Config.BIRD_SIZE, Config.BIRD_SIZE)),
            pygame.transform.scale(pygame.image.load(Config.BIRD_SPRITES[1]), 
                (Config.BIRD_SIZE, Config.BIRD_SIZE)),
            pygame.transform.scale(pygame.image.load(Config.BIRD_SPRITES[2]), 
                (Config.BIRD_SIZE, Config.BIRD_SIZE))
        ],
        'bg1': pygame.image.load(Config.BACKGROUND_LAYERS[0]),
        'bg2': pygame.image.load(Config.BACKGROUND_LAYERS[1]),
        'bg3': pygame.image.load(Config.BACKGROUND_LAYERS[2]),
        'sounds': {
            'wing': pygame.mixer.Sound(Config.SOUND_WING),
            'hit': pygame.mixer.Sound(Config.SOUND_HIT),
            'point': pygame.mixer.Sound(Config.SOUND_POINT)
        }
    }
    return assets