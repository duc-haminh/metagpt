import pygame
from pygame.math import Vector2

def load_image(path, scale=1, convert_alpha=True):
    try:
        if convert_alpha:
            img = pygame.image.load(path).convert_alpha()
        else:
            img = pygame.image.load(path).convert()
        
        if scale != 1:
            size = img.get_size()
            img = pygame.transform.scale(img, (int(size[0] * scale), int(size[1] * scale)))
        return img
    except pygame.error as e:
        print(f"Cannot load image: {path}")
        raise SystemExit(e)

def draw_text(surface, text, font, color, pos, centered=False):
    text_surface = font.render(text, True, color)
    if centered:
        pos = (pos[0] - text_surface.get_width() // 2, pos[1])
    surface.blit(text_surface, pos)