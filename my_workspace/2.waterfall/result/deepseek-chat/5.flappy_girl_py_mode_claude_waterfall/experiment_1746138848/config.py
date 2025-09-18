import pygame
import os
from enum import Enum

# Game constants
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 128, 0)
SKY_BLUE = (135, 206, 235)

# Physics
GRAVITY = 0.5
FLAP_STRENGTH = -8
PIPE_SCROLL_SPEED = 2
PIPE_GAP_SIZE = 150
PIPE_FREQUENCY = 1500  # ms

# Game states
class GameState(Enum):
    START = 0
    PLAYING = 1
    GAME_OVER = 2

# Paths
ASSETS_DIR = 'assets'
FONT_NAME = 'flappy_font.ttf'