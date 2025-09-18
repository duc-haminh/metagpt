# tetris.py
import pygame
import random
from collections import deque

# Constants
GRID_WIDTH = 10
GRID_HEIGHT = 20
CELL_SIZE = 32
WIDTH = CELL_SIZE * (GRID_WIDTH + 6)
HEIGHT = CELL_SIZE * GRID_HEIGHT
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
ORANGE = (255, 165, 0)
GREY = (128, 128, 128)

# Tetrimino shapes and colors
TETRIMINOS = {
    'I': {
        'shape': [
            [1, 1, 1, 1],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0]
        ],
        'color': CYAN
    },
    'O': {
        'shape': [
            [1, 1],
            [1, 1]
        ],
        'color': YELLOW
    },
    'T': {
        'shape': [
            [0, 1, 0],
            [1, 1, 1],
            [0, 0, 0]
        ],
        'color': PURPLE
    },
    'S': {
        'shape': [
            [0, 1, 1],
            [1, 1, 0],
            [0, 0, 0]
        ],
        'color': GREEN
    },
    'Z': {
        'shape': [
            [1, 1, 0],
            [0, 1, 1],
            [0, 0, 0]
        ],
        'color': RED
    },
    'J': {
        'shape': [
            [1, 0, 0],
            [1, 1, 1],
            [0, 0, 0]
        ],
        'color': BLUE
    },
    'L': {
        'shape': [
            [0, 0, 1],
            [1, 1, 1],
            [0, 0, 0]
        ],
        'color': ORANGE
    }
}

WALL_KICKS = {
    'I': [
        [(0, -2), (0, 1), (-1, -2), (2, 1)],
        [(0, -1), (0, 1), (2, -1), (-1, 2)],
        [(0, 2), (0, -1), (1, 2), (-2, -1)],
        [(0, 1), (0, -1), (-2, 1), (1, -2)]
    ],
    'default': [
        [(0, -1), (-1, -1), (2, 0), (2, -1)],
        [(0, 1), (-1, 1), (2, 0), (2, 1)],
        [(0, 1), (1, 1), (-2, 0), (-2, 1)],
        [(0, -1), (1, -1), (-2, 0), (-2, -1)]
    ]
}

class Tetrimino:
    def __init__(self, shape, color):
        self.shape = shape
        self.color = color
        self.rotation = 0
        self.x = GRID_WIDTH // 2 - 2
        self.y = GRID_HEIGHT - 1
        
    def rotate(self, direction):
        self.rotation = (self.rotation + direction) % 4
        self.shape = [list(row) for row in zip(*self.shape[::-1])]
        
    def get_rotated(self, direction):
        new_shape = [row.copy() for row in self.shape]
        for _ in range(direction):
            new_shape = [list(row) for row in zip(*new_shape[::-1])]
        return new_shape

class GameGrid:
    def __init__(self):
        self.matrix = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.spawn_pos = (4, GRID_HEIGHT - 1)
        
    def reset(self):
        self.matrix = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

class TetriminoGenerator:
    def __init__(self):
        self.bag = []
        self.queue = deque()
        self.hold_piece = None
        self.can_hold = True
        self.generate_bag()
        self.refill_queue()
        
    def generate_bag(self):
        pieces = list(TETRIMINOS.keys())
        random.shuffle(pieces)
        self.bag.extend(pieces)
        
    def refill_queue(self):
        while len(self.queue) < 4:
            if not self.bag:
                self.generate_bag()
            self.queue.append(self.bag.pop())
            
    def next_piece(self):
        self.refill_queue()
        piece_type = self.queue.popleft()
        return Tetrimino(TETRIMINOS[piece_type]['shape'], TETRIMINOS[piece_type]['color'])
    
    def hold(self, current_piece):
        if not self.can_hold:
            return None
        self.can_hold = False
        if self.hold_piece is None:
            self.hold_piece = current_piece
            return self.next_piece()
        else:
            new_piece = self.hold_piece
            self.hold_piece = current_piece
            return new_piece

class CollisionDetector:
    @staticmethod
    def check_collision(grid, piece, offset_x=0, offset_y=0):
        for y, row in enumerate(piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    new_x = piece.x + x + offset_x
                    new_y = piece.y - y + offset_y
                    if new_x < 0 or new_x >= GRID_WIDTH or new_y < 0:
                        return True
                    if new_y < GRID_HEIGHT and grid.matrix[new_y][new_x]:
                        return True
        return False
    
    @staticmethod
    def wall_kick_test(piece_type, rotation, direction, grid, piece):
        kicks = WALL_KICKS['I'] if piece_type == 'I' else WALL_KICKS['default']
        tests = kicks[rotation % 4]
        for dx, dy in tests:
            if not CollisionDetector.check_collision(grid, piece, dx, dy):
                return (dx, dy)
        return None

class MovementController:
    def __init__(self, grid):
        self.grid = grid
        
    def move_horizontal(self, piece, direction):
        piece.x += direction
        if CollisionDetector.check_collision(self.grid, piece):
            piece.x -= direction
            return False
        return True
    
    def rotate(self, piece, direction, piece_type):
        original_rotation = piece.rotation
        original_shape = [row.copy() for row in piece.shape]
        piece.rotate(direction)
        kick = CollisionDetector.wall_kick_test(piece_type, original_rotation, direction, self.grid, piece)
        if kick is not None:
            piece.x += kick[0]
            piece.y += kick[1]
            return True
        else:
            piece.rotation = original_rotation
            piece.shape = original_shape
            return False
    
    def hard_drop(self, piece, grid):
        while not CollisionDetector.check_collision(grid, piece, 0, -1):
            piece.y -= 1
        return piece.y

class LineClearer:
    @staticmethod
    def scan_rows(grid):
        full_rows = []
        for y, row in enumerate(grid.matrix):
            if all(cell != 0 for cell in row):
                full_rows.append(y)
        return full_rows
    
    @staticmethod
    def clear_rows(grid, rows):
        for y in sorted(rows, reverse=True):
            del grid.matrix[y]
            grid.matrix.append([0] * GRID_WIDTH)
        return len(rows)

class ScoreManager:
    def __init__(self):
        self.score = 0
        self.level = 1
        self.lines = 0
        self.combo = -1
        self.scoring = {
            1: 100,
            2: 300,
            3: 500,
            4: 800
        }
        
    def add_lines(self, count):
        if count == 0:
            self.combo = -1
            return
        self.lines += count
        self.score += self.scoring.get(count, 0) * self.level
        self.combo += 1
        if self.combo > 0:
            self.score += 50 * self.combo * self.level
        self.level = 1 + self.lines // 10

class GameLoop:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Tetris")
        self.clock = pygame.time.Clock()
        self.grid = GameGrid()
        self.generator = TetriminoGenerator()
        self.movement = MovementController(self.grid)
        self.score_manager = ScoreManager()
        self.current_piece = self.generator.next_piece()
        self.next_pieces = [self.generator.next_piece() for _ in range(3)]
        self.ghost_piece = None
        self.fall_time = 0
        self.fall_speed = 1000
        self.game_over = False
        self.paused = False
        self.state = "PLAYING"
        
    def update_ghost(self):
        ghost = Tetrimino(self.current_piece.shape.copy(), self.current_piece.color)
        ghost.x = self.current_piece.x
        ghost.y = self.current_piece.y
        while not CollisionDetector.check_collision(self.grid, ghost, 0, -1):
            ghost.y -= 1
        self.ghost_piece = ghost
        
    def lock_piece(self):
        for y, row in enumerate(self.current_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    grid_y = self.current_piece.y - y
                    grid_x = self.current_piece.x + x
                    if grid_y >= GRID_HEIGHT:
                        continue
                    self.grid.matrix[grid_y][grid_x] = self.current_piece.color
        lines = LineClearer.scan_rows(self.grid)
        if lines:
            LineClearer.clear_rows(self.grid, lines)
            self.score_manager.add_lines(len(lines))
        self.current_piece = self.generator.next_piece()
        self.next_pieces = self.next_pieces[1:] + [self.generator.next_piece()]
        self.generator.can_hold = True
        if CollisionDetector.check_collision(self.grid, self.current_piece):
            self.game_over = True
            self.state = "GAME_OVER"
            
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.movement.move_horizontal(self.current_piece, -1)
            elif event.key == pygame.K_RIGHT:
                self.movement.move_horizontal(self.current_piece, 1)
            elif event.key == pygame.K_DOWN:
                self.movement.move_horizontal(self.current_piece, 0)
            elif event.key == pygame.K_UP:
                piece_type = [k for k, v in TETRIMINOS.items() if v['color'] == self.current_piece.color][0]
                self.movement.rotate(self.current_piece, 1, piece_type)
            elif event.key == pygame.K_SPACE:
                self.movement.hard_drop(self.current_piece, self.grid)
                self.lock_piece()
            elif event.key == pygame.K_c:
                held = self.generator.hold(self.current_piece)
                if held:
                    self.current_piece = held
            elif event.key == pygame.K_p:
                self.paused = not self.paused
                self.state = "PAUSED" if self.paused else "PLAYING"
            self.update_ghost()
            
    def update(self, delta_time):
        if self.game_over or self.paused:
            return
        self.fall_time += delta_time
        if self.fall_time >= self.fall_speed:
            self.fall_time = 0
            if CollisionDetector.check_collision(self.grid, self.current_piece, 0, -1):
                self.lock_piece()
            else:
                self.current_piece.y -= 1
            self.fall_speed = max(50, 1000 - (self.score_manager.level - 1) * 50)
            
    def draw_grid(self):
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                color = self.grid.matrix[y][x]
                if color:
                    pygame.draw.rect(self.screen, color, 
                        (x * CELL_SIZE, (GRID_HEIGHT - y - 1) * CELL_SIZE, CELL_SIZE-1, CELL_SIZE-1))
                    
    def draw_piece(self, piece, offset_x=0, offset_y=0, alpha=255):
        for y, row in enumerate(piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    rect = pygame.Rect(
                        (piece.x + x + offset_x) * CELL_SIZE,
                        (GRID_HEIGHT - (piece.y - y) - 1 + offset_y) * CELL_SIZE,
                        CELL_SIZE-1, CELL_SIZE-1
                    )
                    surface = pygame.Surface((CELL_SIZE-1, CELL_SIZE-1))
                    surface.set_alpha(alpha)
                    surface.fill(piece.color)
                    self.screen.blit(surface, rect)
                    
    def draw_ui(self):
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {self.score_manager.score}", True, WHITE)
        level_text = font.render(f"Level: {self.score_manager.level}", True, WHITE)
        lines_text = font.render(f"Lines: {self.score_manager.lines}", True, WHITE)
        self.screen.blit(score_text, (CELL_SIZE * (GRID_WIDTH + 1), CELL_SIZE * 2))
        self.screen.blit(level_text, (CELL_SIZE * (GRID_WIDTH + 1), CELL_SIZE * 4))
        self.screen.blit(lines_text, (CELL_SIZE * (GRID_WIDTH + 1), CELL_SIZE * 6))
        
        hold_text = font.render("Hold:", True, WHITE)
        self.screen.blit(hold_text, (CELL_SIZE * (GRID_WIDTH + 1), CELL_SIZE * 10))
        if self.generator.hold_piece:
            self.draw_piece(self.generator.hold_piece, GRID_WIDTH + 1, 11)
            
        next_text = font.render("Next:", True, WHITE)
        self.screen.blit(next_text, (CELL_SIZE * (GRID_WIDTH + 1), CELL_SIZE * 14))
        for i, piece in enumerate(self.next_pieces):
            self.draw_piece(piece, GRID_WIDTH + 1, 15 + i*4)
            
    def draw_game_over(self):
        font = pygame.font.Font(None, 72)
        text = font.render("GAME OVER", True, RED)
        text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2))
        self.screen.blit(text, text_rect)
        
    def draw_pause(self):
        font = pygame.font.Font(None, 72)
        text = font.render("PAUSED", True, WHITE)
        text_rect = text.get_rect(center=(WIDTH//2, HEIGHT//2))
        self.screen.blit(text, text_rect)
        
    def run(self):
        running = True
        while running:
            delta_time = self.clock.get_time()
            self.screen.fill(BLACK)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    self.handle_input(event)
                    
            if self.state == "PLAYING":
                self.update(delta_time)
            elif self.state == "GAME_OVER" and pygame.key.get_pressed()[pygame.K_r]:
                self.__init__()
                
            self.draw_grid()
            if self.ghost_piece:
                self.draw_piece(self.ghost_piece, alpha=100)
            self.draw_piece(self.current_piece)
            self.draw_ui()
            
            if self.game_over:
                self.draw_game_over()
            if self.paused:
                self.draw_pause()
                
            pygame.display.flip()
            self.clock.tick(FPS)
            
        pygame.quit()

if __name__ == "__main__":
    game = GameLoop()
    game.run()