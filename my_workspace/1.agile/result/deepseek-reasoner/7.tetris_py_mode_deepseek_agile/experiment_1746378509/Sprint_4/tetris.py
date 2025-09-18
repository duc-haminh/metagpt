# tetris.py
import pygame
import random

# Game constants
GRID_WIDTH = 10
GRID_HEIGHT = 20
CELL_SIZE = 30
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
COLORS = {
    'I': (0, 255, 255),
    'O': (255, 255, 0),
    'T': (128, 0, 128),
    'L': (255, 165, 0),
    'J': (0, 0, 255),
    'S': (0, 255, 0),
    'Z': (255, 0, 0),
    'BACKGROUND': (0, 0, 0),
    'GRID_LINES': (50, 50, 50)
}

TETRIMINO_SHAPES = {
    'I': {
        'color': COLORS['I'],
        'shape': [
            [[1, 1, 1, 1]],
            [[1], [1], [1], [1]]
        ]
    },
    'O': {
        'color': COLORS['O'],
        'shape': [
            [[1, 1], [1, 1]]
        ]
    },
    'T': {
        'color': COLORS['T'],
        'shape': [
            [[0, 1, 0], [1, 1, 1]],
            [[0, 1], [1, 1], [0, 1]],
            [[1, 1, 1], [0, 1, 0]],
            [[1, 0], [1, 1], [1, 0]]
        ]
    },
    'L': {
        'color': COLORS['L'],
        'shape': [
            [[1, 0], [1, 0], [1, 1]],
            [[1, 1, 1], [1, 0, 0]],
            [[1, 1], [0, 1], [0, 1]],
            [[0, 0, 1], [1, 1, 1]]
        ]
    },
    'J': {
        'color': COLORS['J'],
        'shape': [
            [[0, 1], [0, 1], [1, 1]],
            [[1, 0, 0], [1, 1, 1]],
            [[1, 1], [1, 0], [1, 0]],
            [[1, 1, 1], [0, 0, 1]]
        ]
    },
    'S': {
        'color': COLORS['S'],
        'shape': [
            [[0, 1, 1], [1, 1, 0]],
            [[1, 0], [1, 1], [0, 1]]
        ]
    },
    'Z': {
        'color': COLORS['Z'],
        'shape': [
            [[1, 1, 0], [0, 1, 1]],
            [[0, 1], [1, 1], [1, 0]]
        ]
    }
}

class Tetrimino:
    def __init__(self, shape_type):
        self.shape_type = shape_type
        self.data = TETRIMINO_SHAPES[shape_type]
        self.color = self.data['color']
        self.rotation = 0
        self.shape = self.data['shape'][self.rotation]
        self.x = (GRID_WIDTH - len(self.shape[0])) // 2
        self.y = 0

    def get_blocks(self):
        blocks = []
        for i in range(len(self.shape)):
            for j in range(len(self.shape[i])):
                if self.shape[i][j]:
                    blocks.append((self.x + j, self.y + i))
        return blocks

    def rotate(self, direction):
        new_rotation = (self.rotation + direction) % len(self.data['shape'])
        self.rotation = new_rotation
        self.shape = self.data['shape'][self.rotation]

    def move(self, dx, dy):
        self.x += dx
        self.y += dy

class GameBoard:
    def __init__(self):
        self.width = GRID_WIDTH
        self.height = GRID_HEIGHT
        self.grid = [[None for _ in range(self.width)] for _ in range(self.height)]
        self.current_piece = None

    def check_collision(self, piece):
        for (x, y) in piece.get_blocks():
            if x < 0 or x >= self.width:
                return True
            if y >= self.height:
                return True
            if y >= 0 and self.grid[y][x] is not None:
                return True
        return False

    def merge_piece(self, piece):
        for (x, y) in piece.get_blocks():
            if y >= 0:
                self.grid[y][x] = piece.color

    def clear_lines(self):
        non_full_rows = [row for row in self.grid if not all(row)]
        lines_cleared = self.height - len(non_full_rows)
        self.grid = [[None]*self.width for _ in range(lines_cleared)] + non_full_rows
        return lines_cleared

class GameManager:
    def __init__(self):
        self.score = 0
        self.level = 1
        self.game_state = "PLAYING"
        self.board = GameBoard()
        self.spawn_new_piece()

    def spawn_new_piece(self):
        shape_type = random.choice(list(TETRIMINO_SHAPES.keys()))
        new_piece = Tetrimino(shape_type)
        if self.board.check_collision(new_piece):
            self.game_state = "GAME_OVER"
            return
        self.board.current_piece = new_piece

    def update_score(self, lines_cleared):
        base_scores = {1: 100, 2: 300, 3: 500, 4: 800}
        if lines_cleared in base_scores:
            self.score += base_scores[lines_cleared] * self.level

def draw_grid(surface, manager, offset_x, offset_y):
    # Draw background
    pygame.draw.rect(surface, COLORS['BACKGROUND'], 
                    (offset_x, offset_y, GRID_WIDTH*CELL_SIZE, GRID_HEIGHT*CELL_SIZE))
    
    # Draw grid lines
    for x in range(GRID_WIDTH + 1):
        start = (offset_x + x*CELL_SIZE, offset_y)
        end = (offset_x + x*CELL_SIZE, offset_y + GRID_HEIGHT*CELL_SIZE)
        pygame.draw.line(surface, COLORS['GRID_LINES'], start, end)
    for y in range(GRID_HEIGHT + 1):
        start = (offset_x, offset_y + y*CELL_SIZE)
        end = (offset_x + GRID_WIDTH*CELL_SIZE, offset_y + y*CELL_SIZE)
        pygame.draw.line(surface, COLORS['GRID_LINES'], start, end)
    
    # Draw blocks
    for y in range(manager.board.height):
        for x in range(manager.board.width):
            if manager.board.grid[y][x]:
                rect = (offset_x + x*CELL_SIZE + 1, offset_y + y*CELL_SIZE + 1,
                        CELL_SIZE - 2, CELL_SIZE - 2)
                pygame.draw.rect(surface, manager.board.grid[y][x], rect)
    
    # Draw current piece
    if manager.board.current_piece:
        for (x, y) in manager.board.current_piece.get_blocks():
            if y >= 0:
                rect = (offset_x + x*CELL_SIZE + 1, offset_y + y*CELL_SIZE + 1,
                        CELL_SIZE - 2, CELL_SIZE - 2)
                pygame.draw.rect(surface, manager.board.current_piece.color, rect)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.DOUBLEBUF)
    pygame.display.set_caption("Tetris Clone")
    clock = pygame.time.Clock()
    manager = GameManager()

    gravity_counter = 0
    gravity_interval = 45  # Lower is faster

    running = True
    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if manager.game_state == "PLAYING" and manager.board.current_piece:
                    if event.key == pygame.K_LEFT:
                        manager.board.current_piece.move(-1, 0)
                        if manager.board.check_collision(manager.board.current_piece):
                            manager.board.current_piece.move(1, 0)
                    elif event.key == pygame.K_RIGHT:
                        manager.board.current_piece.move(1, 0)
                        if manager.board.check_collision(manager.board.current_piece):
                            manager.board.current_piece.move(-1, 0)
                    elif event.key == pygame.K_DOWN:
                        manager.board.current_piece.move(0, 1)
                        if manager.board.check_collision(manager.board.current_piece):
                            manager.board.current_piece.move(0, -1)
                            manager.board.merge_piece(manager.board.current_piece)
                            lines = manager.board.clear_lines()
                            manager.update_score(lines)
                            manager.spawn_new_piece()
                    elif event.key == pygame.K_UP:
                        original_rotation = manager.board.current_piece.rotation
                        original_pos = (manager.board.current_piece.x, manager.board.current_piece.y)
                        manager.board.current_piece.rotate(1)
                        if manager.board.check_collision(manager.board.current_piece):
                            manager.board.current_piece.rotation = original_rotation
                            manager.board.current_piece.x, manager.board.current_piece.y = original_pos
                    elif event.key == pygame.K_SPACE:  # Hard drop
                        while True:
                            manager.board.current_piece.move(0, 1)
                            if manager.board.check_collision(manager.board.current_piece):
                                manager.board.current_piece.move(0, -1)
                                break
                        manager.board.merge_piece(manager.board.current_piece)
                        lines = manager.board.clear_lines()
                        manager.update_score(lines)
                        manager.spawn_new_piece()

        # Game logic
        if manager.game_state == "PLAYING" and manager.board.current_piece:
            gravity_counter += 1
            if gravity_counter >= gravity_interval:
                gravity_counter = 0
                manager.board.current_piece.move(0, 1)
                if manager.board.check_collision(manager.board.current_piece):
                    manager.board.current_piece.move(0, -1)
                    manager.board.merge_piece(manager.board.current_piece)
                    lines = manager.board.clear_lines()
                    manager.update_score(lines)
                    manager.spawn_new_piece()
                    if not manager.board.current_piece:
                        manager.game_state = "GAME_OVER"

        # Rendering
        screen.fill((0, 0, 0))
        grid_offset_x = (WINDOW_WIDTH - GRID_WIDTH*CELL_SIZE) // 2
        grid_offset_y = (WINDOW_HEIGHT - GRID_HEIGHT*CELL_SIZE) // 2
        draw_grid(screen, manager, grid_offset_x, grid_offset_y)
        
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()