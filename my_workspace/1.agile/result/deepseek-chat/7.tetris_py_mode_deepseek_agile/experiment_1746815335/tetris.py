# tetris.py
import pygame
import random
from enum import Enum

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SIDEBAR_WIDTH = 200

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)

# Game states
class GameState(Enum):
    MENU = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3

class Tetrimino:
    SHAPES = {
        'I': [[1, 1, 1, 1]],
        'O': [[1, 1], [1, 1]],
        'T': [[0, 1, 0], [1, 1, 1]],
        'L': [[0, 0, 1], [1, 1, 1]],
        'J': [[1, 0, 0], [1, 1, 1]],
        'S': [[0, 1, 1], [1, 1, 0]],
        'Z': [[1, 1, 0], [0, 1, 1]]
    }
    
    COLORS = {
        'I': (0, 255, 255),
        'O': (255, 255, 0),
        'T': (128, 0, 128),
        'L': (255, 165, 0),
        'J': (0, 0, 255),
        'S': (0, 255, 0),
        'Z': (255, 0, 0)
    }
    
    def __init__(self, shape_type):
        self.shape_type = shape_type
        self.shape = self.SHAPES[shape_type]
        self.color = self.COLORS[shape_type]
        self.x = GRID_WIDTH // 2 - len(self.shape[0]) // 2
        self.y = 0
        self.rotation = 0
    
    def rotate(self):
        # Transpose and reverse rows to rotate 90 degrees clockwise
        rotated = list(zip(*self.shape[::-1]))
        self.shape = [list(row) for row in rotated]
    
    def move(self, dx, dy):
        self.x += dx
        self.y += dy
    
    def get_rotated_shape(self):
        rotated = list(zip(*self.shape[::-1]))
        return [list(row) for row in rotated]
    
    def get_cells(self):
        """Returns list of (x, y) coordinates occupied by this piece"""
        cells = []
        for y, row in enumerate(self.shape):
            for x, cell in enumerate(row):
                if cell:
                    cells.append((self.x + x, self.y + y))
        return cells

class GameBoard:
    def __init__(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = self.new_piece()
        self.next_piece = self.new_piece()
        self.score = 0
        self.level = 1
    
    def new_piece(self):
        shape_type = random.choice(list(Tetrimino.SHAPES.keys()))
        return Tetrimino(shape_type)
    
    def is_valid_position(self, piece=None):
        """Check if the current piece is in a valid position"""
        if piece is None:
            piece = self.current_piece
        
        for x, y in piece.get_cells():
            if x < 0 or x >= GRID_WIDTH or y >= GRID_HEIGHT:
                return False
            if y >= 0 and self.grid[y][x]:
                return False
        return True
    
    def place_piece(self):
        """Lock the current piece into the grid"""
        for x, y in self.current_piece.get_cells():
            if y >= 0:  # Only place if above the bottom
                self.grid[y][x] = self.current_piece.color
        
        # Check for completed lines
        self.clear_lines()
        
        # Spawn new piece
        self.current_piece = self.next_piece
        self.next_piece = self.new_piece()
        
        # Check if game over
        if not self.is_valid_position():
            return False
        return True
    
    def clear_lines(self):
        """Remove completed lines and update score"""
        lines_cleared = 0
        new_grid = []
        
        for row in self.grid:
            if all(row):
                lines_cleared += 1
            else:
                new_grid.append(row)
        
        # Add empty rows at the top
        for _ in range(lines_cleared):
            new_grid.insert(0, [0 for _ in range(GRID_WIDTH)])
        
        self.grid = new_grid
        
        # Update score
        if lines_cleared == 1:
            self.score += 100
        elif lines_cleared == 2:
            self.score += 300
        elif lines_cleared == 3:
            self.score += 500
        elif lines_cleared == 4:
            self.score += 800
        
        # Update level every 10 lines
        self.level = 1 + self.score // 1000

class GameManager:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Tetris Clone')
        self.clock = pygame.time.Clock()
        self.game_state = GameState.MENU
        self.board = GameBoard()
        self.fall_time = 0
        self.fall_speed = 0.5  # seconds per cell
        self.last_move_time = 0
        self.move_delay = 0.1  # seconds between repeated moves
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                
                if self.game_state == GameState.PLAYING:
                    if event.key == pygame.K_LEFT:
                        self.move_piece(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.move_piece(1, 0)
                    elif event.key == pygame.K_DOWN:
                        self.move_piece(0, 1)
                    elif event.key == pygame.K_UP:
                        self.rotate_piece()
                    elif event.key == pygame.K_SPACE:
                        self.hard_drop()
                    elif event.key == pygame.K_p:
                        self.game_state = GameState.PAUSED
                
                elif self.game_state == GameState.PAUSED and event.key == pygame.K_p:
                    self.game_state = GameState.PLAYING
                
                elif self.game_state == GameState.MENU and event.key == pygame.K_RETURN:
                    self.start_game()
                
                elif self.game_state == GameState.GAME_OVER and event.key == pygame.K_RETURN:
                    self.reset_game()
        
        return True
    
    def move_piece(self, dx, dy):
        current_time = pygame.time.get_ticks() / 1000
        if current_time - self.last_move_time > self.move_delay:
            self.board.current_piece.move(dx, dy)
            if not self.board.is_valid_position():
                self.board.current_piece.move(-dx, -dy)  # Revert if invalid
            self.last_move_time = current_time
    
    def rotate_piece(self):
        self.board.current_piece.rotate()
        if not self.board.is_valid_position():
            self.board.current_piece.rotate()  # Revert if invalid
            self.board.current_piece.rotate()
            self.board.current_piece.rotate()  # Rotate 3 times to get back
    
    def hard_drop(self):
        while self.board.is_valid_position():
            self.board.current_piece.move(0, 1)
        self.board.current_piece.move(0, -1)  # Move back up one
        self.board.place_piece()
    
    def update(self):
        if self.game_state != GameState.PLAYING:
            return
        
        current_time = pygame.time.get_ticks() / 1000
        if current_time - self.fall_time > self.fall_speed / self.board.level:
            self.board.current_piece.move(0, 1)
            if not self.board.is_valid_position():
                self.board.current_piece.move(0, -1)
                if not self.board.place_piece():
                    self.game_state = GameState.GAME_OVER
            self.fall_time = current_time
    
    def render(self):
        self.screen.fill(BLACK)
        
        if self.game_state == GameState.PLAYING or self.game_state == GameState.PAUSED:
            self.draw_grid()
            self.draw_piece()
            self.draw_next_piece()
            self.draw_score()
            
            if self.game_state == GameState.PAUSED:
                self.draw_text("PAUSED", 40, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        
        elif self.game_state == GameState.MENU:
            self.draw_text("TETRIS", 64, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4)
            self.draw_text("Press ENTER to Start", 30, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        
        elif self.game_state == GameState.GAME_OVER:
            self.draw_text("GAME OVER", 40, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3)
            self.draw_text(f"Score: {self.board.score}", 30, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
            self.draw_text("Press ENTER to Restart", 30, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT * 2 // 3)
        
        pygame.display.flip()
    
    def draw_grid(self):
        # Draw the game grid
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                rect = pygame.Rect(
                    x * GRID_SIZE + (SCREEN_WIDTH - GRID_WIDTH * GRID_SIZE) // 2,
                    y * GRID_SIZE + (SCREEN_HEIGHT - GRID_HEIGHT * GRID_SIZE) // 2,
                    GRID_SIZE, GRID_SIZE
                )
                if self.board.grid[y][x]:
                    pygame.draw.rect(self.screen, self.board.grid[y][x], rect)
                pygame.draw.rect(self.screen, GRAY, rect, 1)
        
        # Draw the current piece
        for x, y in self.board.current_piece.get_cells():
            if y >= 0:  # Only draw if above the bottom
                rect = pygame.Rect(
                    x * GRID_SIZE + (SCREEN_WIDTH - GRID_WIDTH * GRID_SIZE) // 2,
                    y * GRID_SIZE + (SCREEN_HEIGHT - GRID_HEIGHT * GRID_SIZE) // 2,
                    GRID_SIZE, GRID_SIZE
                )
                pygame.draw.rect(self.screen, self.board.current_piece.color, rect)
                pygame.draw.rect(self.screen, WHITE, rect, 1)
    
    def draw_next_piece(self):
        # Draw next piece preview
        self.draw_text("NEXT:", 20, WHITE, SCREEN_WIDTH - SIDEBAR_WIDTH // 2, 100)
        
        for y, row in enumerate(self.board.next_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    rect = pygame.Rect(
                        SCREEN_WIDTH - SIDEBAR_WIDTH // 2 - len(row) * GRID_SIZE // 2 + x * GRID_SIZE,
                        150 + y * GRID_SIZE,
                        GRID_SIZE, GRID_SIZE
                    )
                    pygame.draw.rect(self.screen, self.board.next_piece.color, rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)
    
    def draw_score(self):
        self.draw_text(f"SCORE: {self.board.score}", 20, WHITE, SCREEN_WIDTH - SIDEBAR_WIDTH // 2, 250)
        self.draw_text(f"LEVEL: {self.board.level}", 20, WHITE, SCREEN_WIDTH - SIDEBAR_WIDTH // 2, 300)
    
    def draw_text(self, text, size, color, x, y):
        font = pygame.font.SysFont('Arial', size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(center=(x, y))
        self.screen.blit(text_surface, text_rect)
    
    def start_game(self):
        self.board = GameBoard()
        self.game_state = GameState.PLAYING
        self.fall_time = pygame.time.get_ticks() / 1000
    
    def reset_game(self):
        self.start_game()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.render()
            self.clock.tick(60)
        
        pygame.quit()

if __name__ == "__main__":
    game = GameManager()
    game.run()