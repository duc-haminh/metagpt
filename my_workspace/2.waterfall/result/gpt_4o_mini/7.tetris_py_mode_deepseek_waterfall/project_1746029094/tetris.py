# tetris.py
import pygame
import random

# Constants
WINDOW_WIDTH = 300
WINDOW_HEIGHT = 600
GRID_WIDTH = 10
GRID_HEIGHT = 20
FPS = 60
BACKGROUND_COLOR = (0, 0, 0)

# Tetromino shapes and colors
TETROMINOS = {
    "I": {"coordinates": [(0, 1), (1, 1), (2, 1), (3, 1)], "color": (0, 255, 255)},
    "O": {"coordinates": [(0, 0), (0, 1), (1, 0), (1, 1)], "color": (255, 255, 0)},
    "T": {"coordinates": [(1, 0), (0, 1), (1, 1), (2, 1)], "color": (128, 0, 128)},
    "S": {"coordinates": [(1, 0), (2, 0), (0, 1), (1, 1)], "color": (0, 255, 0)},
    "Z": {"coordinates": [(0, 0), (1, 0), (1, 1), (2, 1)], "color": (255, 0, 0)},
    "J": {"coordinates": [(0, 0), (0, 1), (1, 1), (2, 1)], "color": (0, 0, 255)},
    "L": {"coordinates": [(2, 0), (0, 1), (1, 1), (2, 1)], "color": (255, 165, 0)},
}

# Scoring system
LINE_CLEAR_POINTS = {
    "single": 100,
    "double": 300,
    "triple": 500,
    "tetris": 800,
}

class Tetromino:
    def __init__(self):
        self.shape = random.choice(list(TETROMINOS.keys()))
        self.coordinates = TETROMINOS[self.shape]["coordinates"]
        self.color = TETROMINOS[self.shape]["color"]
        self.position = [GRID_WIDTH // 2 - 1, 0]  # Start in the middle at the top

    def rotate(self):
        # Rotate the tetromino (not implemented for simplicity)
        pass

    def move_left(self):
        self.position[0] -= 1

    def move_right(self):
        self.position[0] += 1

    def soft_drop(self):
        self.position[1] += 1

    def hard_drop(self):
        self.position[1] += 1  # Move down until it hits the bottom (not implemented)

    def get_shape(self):
        return self.coordinates

class Grid:
    def __init__(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

    def add_tetromino(self, tetromino):
        for coord in tetromino.get_shape():
            x, y = coord[0] + tetromino.position[0], coord[1] + tetromino.position[1]
            self.grid[y][x] = 1  # Mark the grid with the tetromino

    def remove_lines(self):
        # Check for full lines and remove them (not implemented)
        pass

    def is_full(self):
        return any(self.grid[0])  # Check if the top row is filled

    def get_grid(self):
        return self.grid

class Score:
    def __init__(self):
        self.score = 0

    def add_score(self, points):
        self.score += points

    def get_score(self):
        return self.score

    def reset_score(self):
        self.score = 0

class GameView:
    def __init__(self, screen):
        self.screen = screen

    def draw_grid(self, grid):
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if grid[y][x] == 1:
                    pygame.draw.rect(self.screen, (255, 255, 255), (x * 30, y * 30, 30, 30), 0)

    def draw_tetromino(self, tetromino):
        for coord in tetromino.get_shape():
            x, y = coord[0] + tetromino.position[0], coord[1] + tetromino.position[1]
            pygame.draw.rect(self.screen, tetromino.color, (x * 30, y * 30, 30, 30), 0)

    def draw_score(self, score):
        font = pygame.font.Font(None, 36)
        text = font.render(f'Score: {score}', True, (255, 255, 255))
        self.screen.blit(text, (10, 10))

    def draw_level(self, level):
        font = pygame.font.Font(None, 36)
        text = font.render(f'Level: {level}', True, (255, 255, 255))
        self.screen.blit(text, (10, 50))

    def draw_game_over(self):
        font = pygame.font.Font(None, 72)
        text = font.render('Game Over', True, (255, 0, 0))
        self.screen.blit(text, (WINDOW_WIDTH // 4, WINDOW_HEIGHT // 3))

class GameController:
    def __init__(self):
        self.grid = Grid()
        self.tetromino = Tetromino()
        self.score = Score()
        self.game_over = False

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.tetromino.move_left()
        if keys[pygame.K_RIGHT]:
            self.tetromino.move_right()
        if keys[pygame.K_DOWN]:
            self.tetromino.soft_drop()
        if keys[pygame.K_UP]:
            self.tetromino.rotate()
        if keys[pygame.K_SPACE]:
            self.tetromino.hard_drop()

    def update_game_state(self):
        if not self.game_over:
            self.tetromino.soft_drop()
            if self.grid.is_full():  # Check for game over condition
                self.game_over = True

    def restart_game(self):
        self.grid = Grid()
        self.tetromino = Tetromino()
        self.score.reset_score()
        self.game_over = False

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    controller = GameController()
    view = GameView(screen)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

        controller.handle_input()
        controller.update_game_state()

        screen.fill(BACKGROUND_COLOR)
        view.draw_grid(controller.grid.get_grid())
        view.draw_tetromino(controller.tetromino)
        view.draw_score(controller.score.get_score())
        if controller.game_over:
            view.draw_game_over()

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()