# tetris.py

import pygame
import random

# Constants
SCREEN_WIDTH = 300
SCREEN_HEIGHT = 600
GRID_WIDTH = 10
GRID_HEIGHT = 20
BLOCK_SIZE = 30
FPS = 60

# Colors
COLORS = {
    "cyan": (0, 255, 255),
    "blue": (0, 0, 255),
    "orange": (255, 165, 0),
    "yellow": (255, 255, 0),
    "green": (0, 255, 0),
    "purple": (128, 0, 128),
    "red": (255, 0, 0),
    "black": (0, 0, 0),
}

# Tetromino shapes
SHAPES = [
    {"name": "I", "coords": [[0, 1], [1, 1], [2, 1], [3, 1]], "color": "cyan"},
    {"name": "J", "coords": [[0, 0], [0, 1], [1, 1], [2, 1]], "color": "blue"},
    {"name": "L", "coords": [[2, 0], [0, 1], [1, 1], [2, 1]], "color": "orange"},
    {"name": "O", "coords": [[0, 0], [0, 1], [1, 0], [1, 1]], "color": "yellow"},
    {"name": "S", "coords": [[1, 0], [2, 0], [0, 1], [1, 1]], "color": "green"},
    {"name": "T", "coords": [[1, 0], [0, 1], [1, 1], [2, 1]], "color": "purple"},
    {"name": "Z", "coords": [[0, 0], [1, 0], [1, 1], [2, 1]], "color": "red"},
]

# Game state
class GameState:
    def __init__(self):
        self.current_state = "Start"

# Tetromino class
class Tetromino:
    def __init__(self, shape):
        self.shape = shape
        self.color = COLORS[shape["color"]]
        self.coordinates = shape["coords"]
        self.x = GRID_WIDTH // 2 - 1
        self.y = 0

    def rotate(self):
        # Rotate around the center point
        new_coords = []
        for x, y in self.coordinates:
            new_x = -y
            new_y = x
            new_coords.append([new_x, new_y])
        self.coordinates = new_coords

# Board class
class Board:
    def __init__(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.placed_pieces = []

    def place_tetromino(self, tetromino):
        for x, y in tetromino.coordinates:
            self.grid[tetromino.y + y][tetromino.x + x] = tetromino.color
            self.placed_pieces.append((tetromino.x + x, tetromino.y + y))

    def clear_lines(self):
        lines_cleared = 0
        for i in range(GRID_HEIGHT):
            if all(self.grid[i]):
                lines_cleared += 1
                del self.grid[i]
                self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])
        return lines_cleared

    def is_valid_position(self, tetromino):
        for x, y in tetromino.coordinates:
            if (tetromino.x + x < 0 or tetromino.x + x >= GRID_WIDTH or
                tetromino.y + y >= GRID_HEIGHT or
                self.grid[tetromino.y + y][tetromino.x + x]):
                return False
        return True

# Score class
class Score:
    def __init__(self):
        self.current_score = 0
        self.level = 1

    def update_score(self, lines_cleared):
        if lines_cleared == 1:
            self.current_score += 100
        elif lines_cleared == 2:
            self.current_score += 300
        elif lines_cleared == 3:
            self.current_score += 500
        elif lines_cleared >= 4:
            self.current_score += 800

# Game class
class TetrisGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Tetris")
        self.clock = pygame.time.Clock()
        self.board = Board()
        self.score = Score()
        self.current_tetromino = self.new_tetromino()
        self.next_tetromino = self.new_tetromino()
        self.fall_time = 0
        self.fall_speed = 500  # milliseconds
        self.game_over = False

    def new_tetromino(self):
        return Tetromino(random.choice(SHAPES))

    def run(self):
        while True:
            self.handle_events()
            if not self.game_over:
                self.update()
            self.draw()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.current_tetromino.x -= 1
                    if not self.board.is_valid_position(self.current_tetromino):
                        self.current_tetromino.x += 1
                elif event.key == pygame.K_RIGHT:
                    self.current_tetromino.x += 1
                    if not self.board.is_valid_position(self.current_tetromino):
                        self.current_tetromino.x -= 1
                elif event.key == pygame.K_DOWN:
                    self.current_tetromino.y += 1
                    if not self.board.is_valid_position(self.current_tetromino):
                        self.current_tetromino.y -= 1
                elif event.key == pygame.K_UP:
                    self.current_tetromino.rotate()
                    if not self.board.is_valid_position(self.current_tetromino):
                        self.current_tetromino.rotate()  # Rotate back

    def update(self):
        self.fall_time += self.clock.get_time()
        if self.fall_time >= self.fall_speed:
            self.current_tetromino.y += 1
            if not self.board.is_valid_position(self.current_tetromino):
                self.current_tetromino.y -= 1
                self.board.place_tetromino(self.current_tetromino)
                lines_cleared = self.board.clear_lines()
                self.score.update_score(lines_cleared)
                self.current_tetromino = self.next_tetromino
                self.next_tetromino = self.new_tetromino()
                if not self.board.is_valid_position(self.current_tetromino):
                    self.game_over = True
            self.fall_time = 0

    def draw(self):
        self.screen.fill(COLORS["black"])
        self.draw_board()
        self.draw_tetromino(self.current_tetromino)
        self.draw_next_tetromino(self.next_tetromino)
        pygame.display.flip()
        self.clock.tick(FPS)

    def draw_board(self):
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.board.grid[y][x]:
                    pygame.draw.rect(self.screen, self.board.grid[y][x],
                                     (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

    def draw_tetromino(self, tetromino):
        for x, y in tetromino.coordinates:
            pygame.draw.rect(self.screen, tetromino.color,
                             ((tetromino.x + x) * BLOCK_SIZE, (tetromino.y + y) * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

    def draw_next_tetromino(self, tetromino):
        for x, y in tetromino.coordinates:
            pygame.draw.rect(self.screen, tetromino.color,
                             (SCREEN_WIDTH - 3 * BLOCK_SIZE + x * BLOCK_SIZE, BLOCK_SIZE * 2 + y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

if __name__ == "__main__":
    game = TetrisGame()
    game.run()