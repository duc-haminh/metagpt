import os

class Config:
    SCREEN_WIDTH = 400
    SCREEN_HEIGHT = 600
    GROUND_HEIGHT = 50
    
    COLORS = {
        'white': (255, 255, 255),
        'black': (0, 0, 0),
        'green': (76, 153, 0),
        'red': (204, 0, 0),
        'gray': (128, 128, 128),
        'ground': (139, 69, 19)
    }
    
    # Physics
    GRAVITY = 0.5
    FLAP_STRENGTH = -9
    BASE_SCROLL_SPEED = 150
    SCROLL_SPEED_INCREASE = 5
    
    # Pipes
    PIPE_WIDTH = 50
    PIPE_SPACING = 200
    BASE_GAP_SIZE = 150
    MIN_PIPE_HEIGHT = 50
    
    # Bird
    BIRD_SIZE = 34
    BIRD_SPRITES = [
        os.path.join('assets', 'bird1.png'),
        os.path.join('assets', 'bird2.png'),
        os.path.join('assets', 'bird3.png')
    ]
    
    # Background
    BACKGROUND_LAYERS = [
        os.path.join('assets', 'bg1.png'),
        os.path.join('assets', 'bg2.png'),
        os.path.join('assets', 'bg3.png')
    ]
    
    # Sound
    SOUND_WING = os.path.join('assets', 'wing.wav')
    SOUND_HIT = os.path.join('assets', 'hit.wav')
    SOUND_POINT = os.path.join('assets', 'point.wav')
    BACKGROUND_MUSIC = os.path.join('assets', 'music.ogg')
    
    # Animation
    ANIMATION_FRAME_TIME = 0.15