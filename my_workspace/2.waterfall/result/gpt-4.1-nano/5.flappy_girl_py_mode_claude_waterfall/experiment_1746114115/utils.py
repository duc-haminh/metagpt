# Utility functions can be added here if needed
# For example, loading images with transparency, collision detection helpers, etc.

def load_image(path, colorkey=None):
    image = pygame.image.load(path)
    if colorkey is not None:
        image.set_colorkey(colorkey)
    return image