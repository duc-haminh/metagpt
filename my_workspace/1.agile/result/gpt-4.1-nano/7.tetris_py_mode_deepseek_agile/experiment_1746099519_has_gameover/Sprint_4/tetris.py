# tetris.py
import pygame
import random

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PLAY_WIDTH = 300  # 10 blocks wide
PLAY_HEIGHT = 600  # 20 blocks high
BLOCK_SIZE = 30

TOP_LEFT_X = (SCREEN_WIDTH - PLAY_WIDTH) // 2
TOP_LEFT_Y = (SCREEN_HEIGHT - PLAY_HEIGHT) // 2

# Shapes and colors
SHAPES = {
    'I': {
        'shape': [[1, 1, 1, 1]],
        'color': (0, 255, 255)  # Cyan
    },
    'O': {
        'shape': [[1, 1],
                  [1, 1]],
        'color': (255, 255, 0)  # Yellow
    },
    'T': {
        'shape': [[0, 1, 0],
                  [1, 1, 1]],
        'color': (128, 0, 128)  # Purple
    },
    'S': {
        'shape': [[0, 1, 1],
                  [1, 1, 0]],
        'color': (0, 255, 0)  # Green
    },
    'Z': {
        'shape': [[1, 1, 0],
                  [0, 1, 1]],
        'color': (255, 0, 0)  # Red
    },
    'J': {
        'shape': [[1, 0, 0],
                  [1, 1, 1]],
        'color': (0, 0, 255)  # Blue
    },
    'L': {
        'shape': [[0, 0, 1],
                  [1, 1, 1]],
        'color': (255, 165, 0)  # Orange
    }
}

# Game constants
GRID_WIDTH = 10
GRID_HEIGHT = 20

# Set up display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Tetris Clone')
clock = pygame.time.Clock()

# Font for score
font = pygame.font.SysFont('Arial', 24)

class Tetrimino:
    def __init__(self, shape_type):
        shape_info = SHAPES[shape_type]
        self.shape = shape_info['shape']
        self.color = shape_info['color']
        # Start position at top center
        self.position = [GRID_WIDTH // 2 - len(self.shape[0]) // 2, 0]
        self.rotation = 0  # Not used explicitly, rotation handled via rotate()

    def rotate(self):
        # Rotate the shape clockwise
        self.shape = [list(row) for row in zip(*self.shape[::-1])]

    def move_left(self):
        self.position[0] -= 1

    def move_right(self):
        self.position[0] += 1

    def move_down(self):
        self.position[1] += 1

    def get_cells(self):
        # Get absolute positions of the shape's blocks
        cells = []
        for i, row in enumerate(self.shape):
            for j, val in enumerate(row):
                if val:
                    x = self.position[0] + j
                    y = self.position[1] + i
                    cells.append((x, y))
        return cells

class GameBoard:
    def __init__(self):
        # Initialize empty grid
        self.grid = [[(0,0,0) for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = None
        self.next_piece = self.get_random_shape()
        self.score = 0

    def get_random_shape(self):
        return random.choice(list(SHAPES.keys()))

    def spawn_new_piece(self):
        shape_type = self.next_piece
        self.next_piece = self.get_random_shape()
        self.current_piece = Tetrimino(shape_type)
        # Check if spawn position is valid; if not, game over
        if self.detect_collision(self.current_piece, dx=0, dy=0):
            return False  # Game over
        return True

    def detect_collision(self, piece, dx=0, dy=0):
        for x, y in piece.get_cells():
            new_x = x + dx
            new_y = y + dy
            if new_x < 0 or new_x >= GRID_WIDTH or new_y < 0 or new_y >= GRID_HEIGHT:
                return True
            if self.grid[new_y][new_x] != (0,0,0):
                return True
        return False

    def lock_piece(self, piece):
        for x, y in piece.get_cells():
            if 0 <= y < GRID_HEIGHT and 0 <= x < GRID_WIDTH:
                self.grid[y][x] = piece.color

    def clear_lines(self):
        lines_cleared = 0
        new_grid = []
        for row in self.grid:
            if all(cell != (0,0,0) for cell in row):
                lines_cleared += 1
            else:
                new_grid.append(row)
        for _ in range(lines_cleared):
            new_grid.insert(0, [(0,0,0) for _ in range(GRID_WIDTH)])
        self.grid = new_grid
        return lines_cleared

    def render(self, surface):
        # Draw grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                color = self.grid[y][x]
                pygame.draw.rect(surface, color,
                                 (TOP_LEFT_X + x * BLOCK_SIZE,
                                  TOP_LEFT_Y + y * BLOCK_SIZE,
                                  BLOCK_SIZE, BLOCK_SIZE), 0)
                # Draw grid lines
                pygame.draw.rect(surface, (40, 40, 40),
                                 (TOP_LEFT_X + x * BLOCK_SIZE,
                                  TOP_LEFT_Y + y * BLOCK_SIZE,
                                  BLOCK_SIZE, BLOCK_SIZE), 1)
        # Draw current piece
        if self.current_piece:
            for x, y in self.current_piece.get_cells():
                if 0 <= y < GRID_HEIGHT and 0 <= x < GRID_WIDTH:
                    pygame.draw.rect(surface, self.current_piece.color,
                                     (TOP_LEFT_X + x * BLOCK_SIZE,
                                      TOP_LEFT_Y + y * BLOCK_SIZE,
                                      BLOCK_SIZE, BLOCK_SIZE), 0)
                    pygame.draw.rect(surface, (40, 40, 40),
                                     (TOP_LEFT_X + x * BLOCK_SIZE,
                                      TOP_LEFT_Y + y * BLOCK_SIZE,
                                      BLOCK_SIZE, BLOCK_SIZE), 1)

class GameManager:
    def __init__(self):
        self.board = GameBoard()
        self.state = 'playing'  # could be 'menu', 'playing', 'paused', 'game_over'
        self.drop_speed = 500  # milliseconds
        self.last_drop_time = pygame.time.get_ticks()

    def start_game(self):
        self.board = GameBoard()
        self.state = 'playing'
        self.drop_speed = 500
        self.last_drop_time = pygame.time.get_ticks()
        self.board.spawn_new_piece()

    def pause_game(self):
        if self.state == 'playing':
            self.state = 'paused'
        elif self.state == 'paused':
            self.state = 'playing'

    def update(self):
        current_time = pygame.time.get_ticks()
        if self.state != 'playing':
            return
        if current_time - self.last_drop_time > self.drop_speed:
            self.move_down()
            self.last_drop_time = current_time

    def move_left(self):
        if self.board.current_piece:
            self.board.current_piece.move_left()
            if self.board.detect_collision(self.board.current_piece):
                self.board.current_piece.position[0] += 1  # revert move

    def move_right(self):
        if self.board.current_piece:
            self.board.current_piece.move_right()
            if self.board.detect_collision(self.board.current_piece):
                self.board.current_piece.position[0] -= 1  # revert move

    def rotate(self):
        if self.board.current_piece:
            original_shape = [row[:] for row in self.board.current_piece.shape]
            self.board.current_piece.rotate()
            if self.board.detect_collision(self.board.current_piece):
                # revert rotation if collision
                self.board.current_piece.shape = original_shape

    def move_down(self):
        if self.board.current_piece:
            self.board.current_piece.move_down()
            if self.board.detect_collision(self.board.current_piece):
                # revert move
                self.board.current_piece.position[1] -= 1
                # Lock piece and spawn new
                self.board.lock_piece(self.board.current_piece)
                lines_cleared = self.board.clear_lines()
                self.update_score(lines_cleared)
                if not self.board.spawn_new_piece():
                    self.state = 'game_over'

    def drop(self):
        # Drop the piece to the bottom
        if self.board.current_piece:
            while not self.board.detect_collision(self.board.current_piece, dy=1):
                self.board.current_piece.move_down()
            self.move_down()  # lock in place

    def update_score(self, lines_cleared):
        if lines_cleared == 1:
            self.board.score += 100
        elif lines_cleared == 2:
            self.board.score += 300
        elif lines_cleared == 3:
            self.board.score += 500
        elif lines_cleared >= 4:
            self.board.score += 800

def draw_text(surface, text, position):
    label = font.render(text, True, (255,255,255))
    surface.blit(label, position)

def main():
    game = GameManager()
    game.start_game()

    running = True
    while running:
        screen.fill((0, 0, 0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    game.move_left()
                elif event.key == pygame.K_RIGHT:
                    game.move_right()
                elif event.key == pygame.K_UP:
                    game.rotate()
                elif event.key == pygame.K_DOWN:
                    game.move_down()
                elif event.key == pygame.K_SPACE:
                    game.drop()
                elif event.key == pygame.K_p:
                    game.pause_game()
                elif event.key == pygame.K_r:
                    game.start_game()

        game.update()

        # Draw game board and score
        game.board.render(screen)
        draw_text(screen, f'Score: {game.board.score}', (20, 20))
        if game.state == 'game_over':
            draw_text(screen, 'Game Over! Press R to Restart', (250, 300))
        elif game.state == 'paused':
            draw_text(screen, 'Paused', (370, 300))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == '__main__':
    main()