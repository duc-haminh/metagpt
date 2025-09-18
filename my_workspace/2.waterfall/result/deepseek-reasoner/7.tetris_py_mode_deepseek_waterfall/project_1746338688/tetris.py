# tetris.py
import pygame
import sys
import random
import json
from datetime import datetime
from enum import Enum

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
BLOCK_SIZE = 30
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
GRID_OFFSET = (50, 50)
FPS = 60

# Colors
COLORS = {
    "I": (0, 240, 240),
    "O": (240, 240, 0),
    "T": (160, 0, 240),
    "S": (0, 240, 0),
    "Z": (240, 0, 0),
    "J": (0, 0, 240),
    "L": (240, 160, 0),
    "GHOST": (100, 100, 100)
}

# Game Constants
SHAPES = {
    "I": [[(-2, 0), (-1, 0), (0, 0), (1, 0)],
          [(0, -2), (0, -1), (0, 0), (0, 1)]],
    "O": [[(0, 0), (1, 0), (0, 1), (1, 1)]]
}

KICK_TABLES = {
    "I": [
        [(0, 0), (-2, 0), (1, 0), (-2, 1), (1, -2)],
        [(0, 0), (-1, 0), (2, 0), (-1, -2), (2, 1)]
    ],
    "JLSTZ": [
        [(0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)],
        [(0, 0), (1, 0), (1, -1), (0, 2), (1, 2)]
    ]
}

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4

class Tetrimino:
    def __init__(self, shape_type):
        self.shape_type = shape_type
        self.color = COLORS[shape_type]
        self.rotation_state = 0
        self.position = (BOARD_WIDTH // 2 - 1, 0)
        self.rotations = SHAPES[shape_type]
        
    def rotate(self, direction, board):
        new_rotation = (self.rotation_state + direction) % len(self.rotations)
        kick_table = KICK_TABLES["I"] if self.shape_type == "I" else KICK_TABLES["JLSTZ"]
        
        for kick in kick_table[self.rotation_state]:
            test_pos = (
                self.position[0] + kick[0],
                self.position[1] + kick[1]
            )
            if not board.check_collision(self, test_pos, new_rotation):
                self.position = test_pos
                self.rotation_state = new_rotation
                return True
        return False

    def move(self, x_offset, y_offset, board):
        new_pos = (self.position[0] + x_offset, self.position[1] + y_offset)
        if not board.check_collision(self, new_pos, self.rotation_state):
            self.position = new_pos
            return True
        return False

    def get_ghost_position(self, board):
        ghost = Tetrimino(self.shape_type)
        ghost.position = self.position
        while ghost.move(0, 1, board):
            pass
        return ghost.position

class Board:
    def __init__(self):
        self.matrix = [[None for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]
        self.buffer_rows = 2
        self.current_piece = None
        self.hold_piece = None
        self.next_pieces = [self._generate_new_piece() for _ in range(5)]
        
    def _generate_new_piece(self):
        return Tetrimino(random.choice(list(SHAPES.keys())))
    
    def check_collision(self, piece, position, rotation):
        for block in piece.rotations[rotation]:
            x = position[0] + block[0]
            y = position[1] + block[1]
            if x < 0 or x >= BOARD_WIDTH or y >= BOARD_HEIGHT:
                return True
            if y >=0 and self.matrix[y][x] is not None:
                return True
        return False
    
    def add_to_matrix(self, piece):
        for block in piece.rotations[piece.rotation_state]:
            x = piece.position[0] + block[0]
            y = piece.position[1] + block[1]
            if y >= 0:
                self.matrix[y][x] = piece.color
                
    def clear_lines(self):
        lines_cleared = []
        for y in range(BOARD_HEIGHT):
            if all(self.matrix[y]):
                lines_cleared.append(y)
                
        for y in lines_cleared:
            del self.matrix[y]
            self.matrix.insert(0, [None]*BOARD_WIDTH)
            
        return len(lines_cleared)

class GameEngine:
    def __init__(self):
        self.state = GameState.MENU
        self.board = Board()
        self.score = 0
        self.level = 1
        self.combo_streak = 0
        self.fall_speed = 1.0
        self.clock = pygame.time.Clock()
        self.dt = 0
        
    def start_new_game(self):
        self.board = Board()
        self.score = 0
        self.level = 1
        self.state = GameState.PLAYING
        self.spawn_new_piece()
        
    def spawn_new_piece(self):
        self.board.current_piece = self.board.next_pieces.pop(0)
        self.board.next_pieces.append(self.board._generate_new_piece())
        
    def update(self):
        if self.state == GameState.PLAYING:
            if not self.board.current_piece.move(0, 1, self.board):
                self.lock_piece()
                
    def lock_piece(self):
        self.board.add_to_matrix(self.board.current_piece)
        lines = self.board.clear_lines()
        self.handle_scoring(lines)
        self.spawn_new_piece()
        
        if self.board.check_collision(self.board.current_piece, 
                                    self.board.current_piece.position, 
                                    self.board.current_piece.rotation_state):
            self.game_over()
            
    def handle_scoring(self, lines_cleared):
        line_scores = {1: 100, 2: 300, 3: 500, 4: 800}
        self.score += line_scores.get(lines_cleared, 0) * self.level
        if lines_cleared > 0:
            self.combo_streak += 1
            self.score += 50 * self.combo_streak * self.level
        else:
            self.combo_streak = 0
            
    def game_over(self):
        self.state = GameState.GAME_OVER

class InputHandler:
    def __init__(self):
        self.keybinds = {
            "left": pygame.K_LEFT,
            "right": pygame.K_RIGHT,
            "rotate_cw": pygame.K_UP,
            "rotate_ccw": pygame.K_z,
            "hard_drop": pygame.K_SPACE,
            "soft_drop": pygame.K_DOWN,
            "hold": pygame.K_c
        }
        self.das_delay = 0.15
        self.arr = 0.03
        self.das_timer = 0
        self.move_direction = 0
        
    def process_input(self, game):
        keys = pygame.key.get_pressed()
        
        # Horizontal movement
        if keys[self.keybinds["left"]]:
            self.handle_das(-1, game)
        elif keys[self.keybinds["right"]]:
            self.handle_das(1, game)
        else:
            self.move_direction = 0
            self.das_timer = 0
            
        # Rotation
        if keys[self.keybinds["rotate_cw"]]:
            game.board.current_piece.rotate(1, game.board)
        if keys[self.keybinds["rotate_ccw"]]:
            game.board.current_piece.rotate(-1, game.board)
            
        # Drops
        if keys[self.keybinds["hard_drop"]]:
            game.board.current_piece.move(0, 1, game.board)
            
    def handle_das(self, direction, game):
        if direction != self.move_direction:
            self.move_direction = direction
            self.das_timer = self.das_delay
            game.board.current_piece.move(direction, 0, game.board)
        else:
            self.das_timer -= game.dt
            if self.das_timer <= 0:
                game.board.current_piece.move(direction, 0, game.board)
                self.das_timer = self.arr

class UIManager:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 
                                             pygame.HWSURFACE | pygame.DOUBLEBUF)
        pygame.display.set_caption("PyTris")
        self.font = pygame.font.Font(None, 36)
        
    def draw_block(self, x, y, color):
        pygame.draw.rect(self.screen, color,
                        (GRID_OFFSET[0] + x * BLOCK_SIZE,
                         GRID_OFFSET[1] + y * BLOCK_SIZE,
                         BLOCK_SIZE - 1, BLOCK_SIZE - 1))
        
    def draw_board(self, board):
        # Draw matrix
        for y in range(BOARD_HEIGHT):
            for x in range(BOARD_WIDTH):
                if board.matrix[y][x]:
                    self.draw_block(x, y, board.matrix[y][x])
                    
        # Draw current piece
        if board.current_piece:
            for block in board.current_piece.rotations[board.current_piece.rotation_state]:
                x = board.current_piece.position[0] + block[0]
                y = board.current_piece.position[1] + block[1]
                if y >= 0:
                    self.draw_block(x, y, board.current_piece.color)
                    
            # Draw ghost
            ghost_pos = board.current_piece.get_ghost_position(board)
            for block in board.current_piece.rotations[board.current_piece.rotation_state]:
                x = ghost_pos[0] + block[0]
                y = ghost_pos[1] + block[1]
                if y >= 0:
                    self.draw_block(x, y, COLORS["GHOST"])
                    
    def draw_sidebar(self, game):
        # Next pieces
        for i, piece in enumerate(game.board.next_pieces[:5]):
            for block in piece.rotations[0]:
                x = 12 + block[0]
                y = 2 + i * 4 + block[1]
                self.draw_block(x, y, piece.color)
                
        # Score
        score_text = self.font.render(f"Score: {game.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (SCREEN_WIDTH - 200, 50))

class DataManager:
    def __init__(self):
        self.high_scores = []
        
    def load_high_scores(self):
        try:
            with open("highscores.json", "r") as f:
                self.high_scores = json.load(f)
        except FileNotFoundError:
            self.high_scores = []
            
    def save_high_scores(self):
        with open("highscores.json", "w") as f:
            json.dump(self.high_scores, f)

def main():
    game = GameEngine()
    ui = UIManager()
    input_handler = InputHandler()
    data_manager = DataManager()
    
    running = True
    while running:
        game.dt = game.clock.tick(FPS) / 1000.0
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game.state == GameState.PLAYING:
                        game.state = GameState.PAUSED
                    elif game.state == GameState.PAUSED:
                        game.state = GameState.PLAYING
                        
        # Game state updates
        if game.state == GameState.PLAYING:
            input_handler.process_input(game)
            game.update()
            
        # Rendering
        ui.screen.fill((0, 0, 0))
        ui.draw_board(game.board)
        ui.draw_sidebar(game)
        pygame.display.flip()

if __name__ == "__main__":
    main()