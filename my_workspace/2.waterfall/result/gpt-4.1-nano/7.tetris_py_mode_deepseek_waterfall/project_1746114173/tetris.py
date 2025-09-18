# tetris.py
import pygame
import random
import json
import os

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
CELL_SIZE = 30
PLAY_AREA_X = 200
PLAY_AREA_Y = 50
FPS = 60

# Colors
COLORS = {
    "cyan": (0, 255, 255),
    "yellow": (255, 255, 0),
    "purple": (128, 0, 128),
    "green": (0, 255, 0),
    "red": (255, 0, 0),
    "blue": (0, 0, 255),
    "orange": (255, 165, 0),
    "black": (0, 0, 0),
    "white": (255, 255, 255)
}

# Tetrimino specifications
TETRIMINOS = {
    "I": {
        "blocks": [[0,1], [1,1], [2,1], [3,1]],
        "rotation_states": 2,
        "color": "cyan"
    },
    "O": {
        "blocks": [[0,0], [1,0], [0,1], [1,1]],
        "rotation_states": 1,
        "color": "yellow"
    },
    "T": {
        "blocks": [[1,0], [0,1], [1,1], [2,1]],
        "rotation_states": 4,
        "color": "purple"
    },
    "S": {
        "blocks": [[1,0], [2,0], [0,1], [1,1]],
        "rotation_states": 2,
        "color": "green"
    },
    "Z": {
        "blocks": [[0,0], [1,0], [1,1], [2,1]],
        "rotation_states": 2,
        "color": "red"
    },
    "J": {
        "blocks": [[0,0], [0,1], [1,1], [2,1]],
        "rotation_states": 4,
        "color": "blue"
    },
    "L": {
        "blocks": [[2,0], [0,1], [1,1], [2,1]],
        "rotation_states": 4,
        "color": "orange"
    }
}

# Scoring system
SCORES = {
    1: 100,
    2: 300,
    3: 500,
    4: 800
}

# Classes

class InputHandler:
    def __init__(self):
        pass

    def get_input(self):
        keys = pygame.key.get_pressed()
        return keys

class GameStateManager:
    def __init__(self):
        self.current_state = 'playing'  # 'playing', 'paused', 'game_over'

    def set_state(self, state):
        self.current_state = state

    def get_state(self):
        return self.current_state

class ScoreManager:
    def __init__(self):
        self.score = 0

    def update_score(self, lines_cleared):
        self.score += SCORES.get(lines_cleared, 0)

    def get_score(self):
        return self.score

class HighScoreManager:
    def __init__(self, filename='highscores.json'):
        self.filename = filename
        self.high_scores = self.load_high_scores()

    def load_high_scores(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                return json.load(f)
        else:
            return []

    def save_high_scores(self):
        with open(self.filename, 'w') as f:
            json.dump(self.high_scores, f)

    def add_score(self, score):
        self.high_scores.append(score)
        self.high_scores = sorted(self.high_scores, reverse=True)[:10]
        self.save_high_scores()

    def get_high_scores(self):
        return self.high_scores

class UIManager:
    def __init__(self):
        pygame.font.init()
        self.font = pygame.font.SysFont('Arial', 24)
        self.current_theme = 'default'
        self.difficulty_level = 1

    def apply_theme(self, theme_name):
        self.current_theme = theme_name

    def set_difficulty(self, level):
        self.difficulty_level = level

    def get_current_theme(self):
        return self.current_theme

    def get_difficulty(self):
        return self.difficulty_level

    def render_ui(self, surface, score, high_scores):
        # Draw score
        score_text = self.font.render(f"Score: {score}", True, COLORS['white'])
        surface.blit(score_text, (PLAY_AREA_X + BOARD_WIDTH * CELL_SIZE + 20, PLAY_AREA_Y))
        # Draw high scores
        y_offset = 50
        high_scores_text = self.font.render("High Scores:", True, COLORS['white'])
        surface.blit(high_scores_text, (PLAY_AREA_X + BOARD_WIDTH * CELL_SIZE + 20, PLAY_AREA_Y + y_offset))
        for idx, hs in enumerate(high_scores):
            hs_text = self.font.render(f"{idx+1}. {hs}", True, COLORS['white'])
            surface.blit(hs_text, (PLAY_AREA_X + BOARD_WIDTH * CELL_SIZE + 20, PLAY_AREA_Y + y_offset + 30 * (idx+1)))

class AudioManager:
    def __init__(self):
        pygame.mixer.init()
        self.sounds = {}
        # Load sounds here if available
        # Example:
        # self.sounds['rotate'] = pygame.mixer.Sound('rotate.wav')
        # For placeholder, no actual sounds

    def play_sound(self, effect):
        # effect is a key to self.sounds
        if effect in self.sounds:
            self.sounds[effect].play()

    def stop_sound(self):
        pass

    def play_music(self):
        pass

    def stop_music(self):
        pass

class Piece:
    def __init__(self, shape, position):
        self.shape = shape
        self.rotation = 0
        self.position = position  # (x, y)
        self.blocks = TETRIMINOS[shape]['blocks']
        self.color = COLORS[TETRIMINOS[shape]['color']]
        self.rotation_states = TETRIMINOS[shape]['rotation_states']

    def get_blocks(self):
        # Return absolute positions of blocks
        blocks = []
        for x, y in self.blocks:
            # Apply rotation
            rx, ry = self.rotate_point(x, y, self.rotation)
            abs_x = self.position[0] + rx
            abs_y = self.position[1] + ry
            blocks.append((abs_x, abs_y))
        return blocks

    def rotate_point(self, x, y, rotation):
        # rotation: 0,1,2,3
        for _ in range(rotation):
            x, y = y, -x
        return x, y

    def move_left(self):
        self.position = (self.position[0] - 1, self.position[1])

    def move_right(self):
        self.position = (self.position[0] + 1, self.position[1])

    def move_down(self):
        self.position = (self.position[0], self.position[1] + 1)

    def rotate(self):
        self.rotation = (self.rotation + 1) % self.rotation_states

    def rotate_back(self):
        self.rotation = (self.rotation - 1) % self.rotation_states

class GameBoard:
    def __init__(self):
        self.grid = [[None for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]

    def check_collision(self, piece):
        for x, y in piece.get_blocks():
            if x < 0 or x >= BOARD_WIDTH or y < 0 or y >= BOARD_HEIGHT:
                return True
            if self.grid[y][x] is not None:
                return True
        return False

    def lock_piece(self, piece):
        for x, y in piece.get_blocks():
            if 0 <= y < BOARD_HEIGHT and 0 <= x < BOARD_WIDTH:
                self.grid[y][x] = piece.color

    def clear_lines(self):
        lines_cleared = 0
        new_grid = []
        for row in self.grid:
            if all(cell is not None for cell in row):
                lines_cleared += 1
            else:
                new_grid.append(row)
        for _ in range(lines_cleared):
            new_grid.insert(0, [None for _ in range(BOARD_WIDTH)])
        self.grid = new_grid
        return lines_cleared

    def is_game_over(self):
        # If any cell in top row is occupied
        return any(cell is not None for cell in self.grid[0])

class Renderer:
    def __init__(self, surface):
        self.surface = surface

    def draw_board(self, grid):
        for y in range(BOARD_HEIGHT):
            for x in range(BOARD_WIDTH):
                color = grid[y][x] if grid[y][x] is not None else COLORS['black']
                rect = pygame.Rect(PLAY_AREA_X + x * CELL_SIZE, PLAY_AREA_Y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.surface, color, rect)
                pygame.draw.rect(self.surface, COLORS['black'], rect, 1)

    def draw_piece(self, piece):
        for x, y in piece.get_blocks():
            if 0 <= y < BOARD_HEIGHT and 0 <= x < BOARD_WIDTH:
                rect = pygame.Rect(PLAY_AREA_X + x * CELL_SIZE, PLAY_AREA_Y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.surface, piece.color, rect)
                pygame.draw.rect(self.surface, COLORS['black'], rect, 1)

    def draw_next_piece(self, next_piece):
        font = pygame.font.SysFont('Arial', 24)
        text = font.render("Next:", True, COLORS['white'])
        self.surface.blit(text, (PLAY_AREA_X + BOARD_WIDTH * CELL_SIZE + 20, PLAY_AREA_Y + 200))
        for x, y in next_piece.blocks:
            rect = pygame.Rect(PLAY_AREA_X + (x + 0.5) * CELL_SIZE + 100, PLAY_AREA_Y + (y + 2) * CELL_SIZE + 200, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self.surface, next_piece.color, rect)
            pygame.draw.rect(self.surface, COLORS['black'], rect, 1)

    def draw_score(self, score):
        font = pygame.font.SysFont('Arial', 24)
        text = font.render(f"Score: {score}", True, COLORS['white'])
        self.surface.blit(text, (PLAY_AREA_X + BOARD_WIDTH * CELL_SIZE + 20, PLAY_AREA_Y + 50))

    def draw_ui(self, score, high_scores):
        self.draw_score(score)
        # Additional UI elements can be added here

    def draw_overlays(self, message):
        font = pygame.font.SysFont('Arial', 48)
        overlay = font.render(message, True, COLORS['white'])
        rect = overlay.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.surface.blit(overlay, rect)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Tetris Clone")
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)

        self.input_handler = InputHandler()
        self.game_state_manager = GameStateManager()
        self.score_manager = ScoreManager()
        self.high_score_manager = HighScoreManager()
        self.ui_manager = UIManager()
        self.audio_manager = AudioManager()
        self.game_board = GameBoard()

        self.current_piece = None
        self.next_piece = None
        self.drop_timer = 0
        self.drop_interval = 500  # milliseconds
        self.running = True

        self.initialize()

    def initialize(self):
        self.spawn_new_piece()
        self.spawn_next_piece()

    def spawn_new_piece(self):
        shape = random.choice(list(TETRIMINOS.keys()))
        position = (BOARD_WIDTH // 2 - 2, 0)
        self.current_piece = Piece(shape, position)

    def spawn_next_piece(self):
        shape = random.choice(list(TETRIMINOS.keys()))
        self.next_piece = Piece(shape, (BOARD_WIDTH // 2 - 2, 0))

    def handle_input(self):
        keys = pygame.key.get_pressed()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    # Pause toggle
                    if self.game_state_manager.get_state() == 'playing':
                        self.game_state_manager.set_state('paused')
                    elif self.game_state_manager.get_state() == 'paused':
                        self.game_state_manager.set_state('playing')
                elif event.key == pygame.K_r:
                    # Restart
                    self.restart_game()
                elif event.key == pygame.K_LEFT:
                    self.move_current_piece(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    self.move_current_piece(1, 0)
                elif event.key == pygame.K_DOWN:
                    self.move_current_piece(0, 1)
                elif event.key == pygame.K_UP:
                    self.rotate_current_piece()
                elif event.key == pygame.K_SPACE:
                    self.hard_drop()

    def move_current_piece(self, dx, dy):
        if self.current_piece is None:
            return
        original_position = self.current_piece.position
        self.current_piece.move_left() if dx == -1 else self.current_piece.move_right() if dx == 1 else None
        if dy == 1:
            self.current_piece.move_down()
        if self.game_board.check_collision(self.current_piece):
            # revert move
            self.current_piece.position = original_position
        else:
            pass

    def rotate_current_piece(self):
        if self.current_piece is None:
            return
        self.current_piece.rotate()
        if self.game_board.check_collision(self.current_piece):
            self.current_piece.rotate_back()

    def hard_drop(self):
        if self.current_piece is None:
            return
        while True:
            self.current_piece.move_down()
            if self.game_board.check_collision(self.current_piece):
                self.current_piece.position = (self.current_piece.position[0], self.current_piece.position[1] - 1)
                break
        self.lock_piece()

    def lock_piece(self):
        self.game_board.lock_piece(self.current_piece)
        lines_cleared = self.game_board.clear_lines()
        self.score_manager.update_score(lines_cleared)
        if self.game_board.is_game_over():
            self.game_state_manager.set_state('game_over')
            self.high_score_manager.add_score(self.score_manager.get_score())
        else:
            self.spawn_new_piece()
            self.spawn_next_piece()

    def update(self, delta_time):
        if self.game_state_manager.get_state() != 'playing':
            return
        self.drop_timer += delta_time
        if self.drop_timer >= self.drop_interval:
            self.drop_timer = 0
            self.current_piece.move_down()
            if self.game_board.check_collision(self.current_piece):
                self.current_piece.position = (self.current_piece.position[0], self.current_piece.position[1] - 1)
                self.lock_piece()

    def render(self):
        self.screen.fill(COLORS['black'])
        self.renderer.draw_board(self.game_board.grid)
        if self.current_piece:
            self.renderer.draw_piece(self.current_piece)
        self.renderer.draw_next_piece(self.next_piece)
        self.ui_manager.render_ui(self.screen, self.score_manager.get_score(), self.high_score_manager.get_high_scores())
        if self.game_state_manager.get_state() == 'game_over':
            self.renderer.draw_overlays("Game Over")
        pygame.display.flip()

    def restart_game(self):
        self.game_board = GameBoard()
        self.score_manager = ScoreManager()
        self.spawn_new_piece()
        self.spawn_next_piece()
        self.game_state_manager.set_state('playing')

    def main_loop(self):
        while self.running:
            delta_time = self.clock.tick(FPS)
            self.handle_input()
            self.update(delta_time)
            self.render()
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.main_loop()