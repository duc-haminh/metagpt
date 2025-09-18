# tetris.py

import pygame
import random

# Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRID_WIDTH = 10
GRID_HEIGHT = 20
CELL_SIZE = 30
FPS = 60

# Tetrimino shapes and colors
TETRIMINOS = {
    "I": {"shape": [[1, 1, 1, 1]], "color": (0, 255, 255)},
    "O": {"shape": [[1, 1], [1, 1]], "color": (255, 255, 0)},
    "T": {"shape": [[0, 1, 0], [1, 1, 1]], "color": (128, 0, 128)},
    "S": {"shape": [[0, 1, 1], [1, 1, 0]], "color": (0, 255, 0)},
    "Z": {"shape": [[1, 1, 0], [0, 1, 1]], "color": (255, 0, 0)},
    "J": {"shape": [[1, 0, 0], [1, 1, 1]], "color": (0, 0, 255)},
    "L": {"shape": [[0, 0, 1], [1, 1, 1]], "color": (255, 165, 0)},
}

class Tetrimino:
    def __init__(self, shape, color):
        self.shape = shape
        self.color = color
        self.position = [GRID_WIDTH // 2 - len(shape[0]) // 2, 0]  # Start in the middle at the top
        self.rotation = 0

    def rotate(self):
        self.shape = [list(row) for row in zip(*self.shape[::-1])]  # Rotate 90 degrees

class GameBoard:
    def __init__(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = None

    def spawn_tetrimino(self):
        tetrimino_type = random.choice(list(TETRIMINOS.keys()))
        tetrimino_info = TETRIMINOS[tetrimino_type]
        self.current_piece = Tetrimino(tetrimino_info["shape"], tetrimino_info["color"])

    def check_collision(self):
        for y, row in enumerate(self.current_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    grid_x = self.current_piece.position[0] + x
                    grid_y = self.current_piece.position[1] + y
                    if grid_x < 0 or grid_x >= GRID_WIDTH or grid_y >= GRID_HEIGHT or (grid_y >= 0 and self.grid[grid_y][grid_x]):
                        return True
        return False

    def place_tetrimino(self):
        for y, row in enumerate(self.current_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    grid_x = self.current_piece.position[0] + x
                    grid_y = self.current_piece.position[1] + y
                    if grid_y >= 0:  # Only place if it's above the bottom
                        self.grid[grid_y][grid_x] = 1

    def clear_lines(self):
        lines_cleared = 0
        for i in range(GRID_HEIGHT):
            if all(self.grid[i]):
                lines_cleared += 1
                del self.grid[i]
                self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])  # Add a new empty line at the top
        return lines_cleared

class GameManager:
    def __init__(self):
        self.score = 0
        self.game_state = "playing"
        self.board = GameBoard()
        self.board.spawn_tetrimino()

    def update_score(self, lines_cleared):
        if lines_cleared > 0:
            self.score += {1: 100, 2: 300, 3: 500, 4: 800}[lines_cleared]

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    game_manager = GameManager()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    game_manager.board.current_piece.position[0] -= 1
                    if game_manager.board.check_collision():
                        game_manager.board.current_piece.position[0] += 1
                elif event.key == pygame.K_RIGHT:
                    game_manager.board.current_piece.position[0] += 1
                    if game_manager.board.check_collision():
                        game_manager.board.current_piece.position[0] -= 1
                elif event.key == pygame.K_DOWN:
                    game_manager.board.current_piece.position[1] += 1
                    if game_manager.board.check_collision():
                        game_manager.board.current_piece.position[1] -= 1
                elif event.key == pygame.K_UP:
                    game_manager.board.current_piece.rotate()
                    if game_manager.board.check_collision():
                        game_manager.board.current_piece.rotate()  # Rotate back

        # Gravity
        game_manager.board.current_piece.position[1] += 1
        if game_manager.board.check_collision():
            game_manager.board.current_piece.position[1] -= 1
            game_manager.board.place_tetrimino()
            lines_cleared = game_manager.board.clear_lines()
            game_manager.update_score(lines_cleared)
            game_manager.board.spawn_tetrimino()
            if game_manager.board.check_collision():  # Game over condition
                game_manager.game_state = "game over"

        # Drawing
        screen.fill((0, 0, 0))  # Clear screen
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if game_manager.board.grid[y][x]:
                    pygame.draw.rect(screen, (255, 255, 255), (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE), 0)

        # Draw current Tetrimino
        for y, row in enumerate(game_manager.board.current_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(screen, game_manager.board.current_piece.color, 
                                     ((game_manager.board.current_piece.position[0] + x) * CELL_SIZE, 
                                      (game_manager.board.current_piece.position[1] + y) * CELL_SIZE, 
                                      CELL_SIZE, CELL_SIZE), 0)

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()