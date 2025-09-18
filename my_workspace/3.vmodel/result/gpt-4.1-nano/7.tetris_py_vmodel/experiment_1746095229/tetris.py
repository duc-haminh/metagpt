# tetris.py
import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 300  # 10 columns * 30 px
SCREEN_HEIGHT = 600  # 20 rows * 30 px
BLOCK_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20

# Colors (R, G, B)
COLORS = {
    'I': (0, 255, 255),
    'J': (0, 0, 255),
    'L': (255, 165, 0),
    'O': (255, 255, 0),
    'S': (0, 255, 0),
    'T': (160, 32, 240),
    'Z': (255, 0, 0),
    'EMPTY': (0, 0, 0),
    'GRID_LINES': (40, 40, 40)
}

# Shapes and their rotation states
SHAPES = {
    'I': [
        [[0,0,0,0],
         [1,1,1,1],
         [0,0,0,0],
         [0,0,0,0]],
        [[0,0,1,0],
         [0,0,1,0],
         [0,0,1,0],
         [0,0,1,0]],
        [[0,0,0,0],
         [0,0,0,0],
         [1,1,1,1],
         [0,0,0,0]],
        [[0,1,0,0],
         [0,1,0,0],
         [0,1,0,0],
         [0,1,0,0]],
    ],
    'J': [
        [[1,0,0],
         [1,1,1],
         [0,0,0]],
        [[0,1,1],
         [0,1,0],
         [0,1,0]],
        [[0,0,0],
         [1,1,1],
         [0,0,1]],
        [[0,1,0],
         [0,1,0],
         [1,1,0]],
    ],
    'L': [
        [[0,0,1],
         [1,1,1],
         [0,0,0]],
        [[0,1,0],
         [0,1,0],
         [0,1,1]],
        [[0,0,0],
         [1,1,1],
         [1,0,0]],
        [[1,1,0],
         [0,1,0],
         [0,1,0]],
    ],
    'O': [
        [[1,1],
         [1,1]],
        [[1,1],
         [1,1]],
        [[1,1],
         [1,1]],
        [[1,1],
         [1,1]],
    ],
    'S': [
        [[0,1,1],
         [1,1,0],
         [0,0,0]],
        [[0,1,0],
         [0,1,1],
         [0,0,1]],
        [[0,0,0],
         [0,1,1],
         [1,1,0]],
        [[1,0,0],
         [1,1,0],
         [0,1,0]],
    ],
    'T': [
        [[0,1,0],
         [1,1,1],
         [0,0,0]],
        [[0,1,0],
         [0,1,1],
         [0,1,0]],
        [[0,0,0],
         [1,1,1],
         [0,1,0]],
        [[0,1,0],
         [1,1,0],
         [0,1,0]],
    ],
    'Z': [
        [[1,1,0],
         [0,1,1],
         [0,0,0]],
        [[0,0,1],
         [0,1,1],
         [0,1,0]],
        [[0,0,0],
         [1,1,0],
         [0,1,1]],
        [[0,1,0],
         [1,1,0],
         [1,0,0]],
    ],
}

# Map shape to color
SHAPE_COLORS = {
    'I': COLORS['I'],
    'J': COLORS['J'],
    'L': COLORS['L'],
    'O': COLORS['O'],
    'S': COLORS['S'],
    'T': COLORS['T'],
    'Z': COLORS['Z']
}

# Data Structures
class Tetrimino:
    def __init__(self, shape):
        self.shape = shape
        self.rotation = 0
        self.position = [0, GRID_WIDTH // 2 - 2]  # row, col
        self.shape_states = SHAPES[shape]
        self.color = SHAPE_COLORS[shape]

    def get_blocks(self):
        return self.shape_states[self.rotation]

    def rotate(self):
        self.rotation = (self.rotation + 1) % len(self.shape_states)

    def rotate_counter(self):
        self.rotation = (self.rotation - 1) % len(self.shape_states)

class GameState:
    def __init__(self):
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.status = 'Start'  # 'Playing', 'Paused', 'GameOver'
        self.active_piece = None
        self.next_piece = None
        self.hold_piece = None
        self.can_hold = True  # To prevent multiple holds per drop

# Component Classes
class TetriminoGenerator:
    def __init__(self):
        self.bag = []
        self.shapes = list(SHAPES.keys())

    def generateNext(self):
        if not self.bag:
            self.bag = self.shapes[:]
            random.shuffle(self.bag)
        shape = self.bag.pop()
        return Tetrimino(shape)

class MovementController:
    def __init__(self, game_state, collision_detector):
        self.game_state = game_state
        self.collision_detector = collision_detector

    def moveLeft(self):
        piece = self.game_state.active_piece
        original_col = piece.position[1]
        new_col = original_col - 1
        if not self.collision_detector.detectCollision(piece, (piece.position[0], new_col)):
            piece.position[1] = new_col

    def moveRight(self):
        piece = self.game_state.active_piece
        original_col = piece.position[1]
        new_col = original_col + 1
        if not self.collision_detector.detectCollision(piece, (piece.position[0], new_col)):
            piece.position[1] = new_col

    def moveDown(self):
        piece = self.game_state.active_piece
        original_row = piece.position[0]
        new_row = original_row + 1
        if not self.collision_detector.detectCollision(piece, (new_row, piece.position[1])):
            piece.position[0] = new_row
            return True
        else:
            return False

    def rotate(self):
        piece = self.game_state.active_piece
        original_rotation = piece.rotation
        piece.rotate()
        if self.collision_detector.detectCollision(piece, tuple(piece.position)):
            # Try wall kicks or revert
            # For simplicity, revert rotation if collision
            for _ in range(3):
                piece.rotate_counter()
                if not self.collision_detector.detectCollision(piece, tuple(piece.position)):
                    return
            # Revert to original rotation if all fails
            for _ in range(1, original_rotation + 1):
                piece.rotate_counter()

    def hardDrop(self):
        while self.moveDown():
            pass
        # After dropping, lock the piece
        return

    def hold(self):
        if not self.game_state.can_hold:
            return
        hold_piece = self.game_state.hold_piece
        current_piece = self.game_state.active_piece
        if hold_piece is None:
            self.game_state.hold_piece = current_piece
            self.spawn_new_piece()
        else:
            self.game_state.hold_piece = current_piece
            self.game_state.active_piece = hold_piece
            self.game_state.active_piece.position = [0, GRID_WIDTH // 2 - 2]
        self.game_state.can_hold = False

    def spawn_new_piece(self):
        generator = TetriminoGenerator()
        new_piece = generator.generateNext()
        self.game_state.active_piece = new_piece
        self.game_state.can_hold = True
        # Check for game over
        if self.collision_detector.detectCollision(new_piece, new_piece.position):
            self.game_state.status = 'GameOver'

class CollisionDetector:
    def __init__(self, game_state):
        self.game_state = game_state

    def detectCollision(self, piece, position):
        shape = piece.get_blocks()
        for i, row in enumerate(shape):
            for j, cell in enumerate(row):
                if cell:
                    r = position[0] + i
                    c = position[1] + j
                    if r < 0 or r >= GRID_HEIGHT or c < 0 or c >= GRID_WIDTH:
                        return True
                    if self.game_state.grid[r][c]:
                        return True
        return False

    def resolveCollision(self):
        # Lock the piece in place
        self.lockPiece()

    def lockPiece(self):
        piece = self.game_state.active_piece
        shape = piece.get_blocks()
        for i, row in enumerate(shape):
            for j, cell in enumerate(row):
                if cell:
                    r = piece.position[0] + i
                    c = piece.position[1] + j
                    if 0 <= r < GRID_HEIGHT and 0 <= c < GRID_WIDTH:
                        self.game_state.grid[r][c] = piece.color
        # After locking, check for line clears
        line_clearer = LineClearer(self.game_state)
        lines_cleared = line_clearer.checkAndClearLines()
        # Update score
        score_manager = ScoreManager(self.game_state)
        score_manager.updateScore(lines_cleared)
        # Spawn new piece
        movement = MovementController(self.game_state, self)
        movement.spawn_new_piece()

class LineClearer:
    def __init__(self, game_state):
        self.game_state = game_state

    def checkAndClearLines(self):
        lines_to_clear = []
        for i in range(GRID_HEIGHT):
            if all(self.game_state.grid[i][j] for j in range(GRID_WIDTH)):
                lines_to_clear.append(i)
        for i in lines_to_clear:
            del self.game_state.grid[i]
            self.game_state.grid.insert(0, [None for _ in range(GRID_WIDTH)])
        return len(lines_to_clear)

class ScoreManager:
    def __init__(self, game_state):
        self.game_state = game_state

    def updateScore(self, lines_cleared):
        # Scoring rules
        scores = {1: 40, 2: 100, 3: 300, 4: 1200}
        if lines_cleared > 0:
            self.game_state.score += scores.get(lines_cleared, 0) * self.game_state.level
            self.game_state.lines_cleared += lines_cleared
            # Level up every 10 lines
            if self.game_state.lines_cleared >= self.game_state.level * 10:
                self.game_state.level += 1

class LevelManager:
    def __init__(self, game_state):
        self.game_state = game_state

    def adjustSpeed(self):
        # Speed increases with level
        pass  # Handled in main loop via fall speed

class UIRenderer:
    def __init__(self, screen, game_state):
        self.screen = screen
        self.game_state = game_state
        self.font = pygame.font.SysFont('Arial', 20)

    def drawPlayfield(self):
        for r in range(GRID_HEIGHT):
            for c in range(GRID_WIDTH):
                color = self.game_state.grid[r][c] or COLORS['EMPTY']
                pygame.draw.rect(self.screen, color,
                                 (c * BLOCK_SIZE, r * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
        # Draw grid lines
        for r in range(GRID_HEIGHT):
            pygame.draw.line(self.screen, COLORS['GRID_LINES'],
                             (0, r * BLOCK_SIZE),
                             (GRID_WIDTH * BLOCK_SIZE, r * BLOCK_SIZE))
        for c in range(GRID_WIDTH):
            pygame.draw.line(self.screen, COLORS['GRID_LINES'],
                             (c * BLOCK_SIZE, 0),
                             (c * BLOCK_SIZE, GRID_HEIGHT * BLOCK_SIZE))
        # Draw active piece
        self.drawActivePiece()

    def drawActivePiece(self):
        piece = self.game_state.active_piece
        shape = piece.get_blocks()
        for i, row in enumerate(shape):
            for j, cell in enumerate(row):
                if cell:
                    r = piece.position[0] + i
                    c = piece.position[1] + j
                    if 0 <= r < GRID_HEIGHT and 0 <= c < GRID_WIDTH:
                        pygame.draw.rect(self.screen, piece.color,
                                         (c * BLOCK_SIZE, r * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

    def drawNextPiece(self):
        # Draw next piece at fixed position
        if self.game_state.next_piece:
            shape = self.game_state.next_piece.get_blocks()
            start_x = GRID_WIDTH * BLOCK_SIZE + 20
            start_y = 20
            for i, row in enumerate(shape):
                for j, cell in enumerate(row):
                    if cell:
                        pygame.draw.rect(self.screen, self.game_state.next_piece.color,
                                         (start_x + j * BLOCK_SIZE, start_y + i * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

    def drawHoldArea(self):
        # Draw hold area
        start_x = GRID_WIDTH * BLOCK_SIZE + 20
        start_y = 150
        label = self.font.render("Hold", True, (255,255,255))
        self.screen.blit(label, (start_x, start_y - 20))
        hold_piece = self.game_state.hold_piece
        if hold_piece:
            shape = hold_piece.get_blocks()
            for i, row in enumerate(shape):
                for j, cell in enumerate(row):
                    if cell:
                        pygame.draw.rect(self.screen, hold_piece.color,
                                         (start_x + j * BLOCK_SIZE, start_y + i * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

    def drawScoreAndLevel(self):
        score_text = self.font.render(f"Score: {self.game_state.score}", True, (255,255,255))
        level_text = self.font.render(f"Level: {self.game_state.level}", True, (255,255,255))
        self.screen.blit(score_text, (GRID_WIDTH * BLOCK_SIZE + 20, 300))
        self.screen.blit(level_text, (GRID_WIDTH * BLOCK_SIZE + 20, 330))

    def drawGameStates(self):
        if self.game_state.status == 'Paused':
            pause_text = self.font.render("Paused", True, (255,255,255))
            self.screen.blit(pause_text, (SCREEN_WIDTH//2 - 40, SCREEN_HEIGHT//2))
        elif self.game_state.status == 'GameOver':
            over_text = self.font.render("Game Over", True, (255,0,0))
            self.screen.blit(over_text, (SCREEN_WIDTH//2 - 50, SCREEN_HEIGHT//2))

    def render(self):
        self.screen.fill(COLORS['EMPTY'])
        self.drawPlayfield()
        self.drawNextPiece()
        self.drawHoldArea()
        self.drawScoreAndLevel()
        self.drawGameStates()
        pygame.display.update()

# Main Game Loop
def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH + 150, SCREEN_HEIGHT))
    pygame.display.set_caption("Tetris")
    clock = pygame.time.Clock()

    game_state = GameState()
    generator = TetriminoGenerator()
    collision_detector = CollisionDetector(game_state)
    movement_controller = MovementController(game_state, collision_detector)
    renderer = UIRenderer(screen, game_state)

    # Generate first pieces
    game_state.next_piece = generator.generateNext()
    game_state.active_piece = generator.generateNext()

    fall_speed = 0.5  # seconds
    fall_timer = 0
    level_speed_increase = 0.05

    game_state.status = 'Playing'

    while True:
        delta_time = clock.tick(60) / 1000  # seconds
        fall_timer += delta_time

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if game_state.status == 'Playing':
                    if event.key == pygame.K_LEFT:
                        movement_controller.moveLeft()
                    elif event.key == pygame.K_RIGHT:
                        movement_controller.moveRight()
                    elif event.key == pygame.K_DOWN:
                        moved = movement_controller.moveDown()
                        if not moved:
                            collision_detector.resolveCollision()
                    elif event.key == pygame.K_UP:
                        movement_controller.rotate()
                    elif event.key == pygame.K_SPACE:
                        movement_controller.hardDrop()
                        collision_detector.resolveCollision()
                    elif event.key == pygame.K_c:
                        movement_controller.hold()
                    elif event.key == pygame.K_p:
                        game_state.status = 'Paused'
                elif game_state.status == 'Paused':
                    if event.key == pygame.K_p:
                        game_state.status = 'Playing'
                elif game_state.status == 'GameOver':
                    if event.key == pygame.K_r:
                        # Restart game
                        game_state = GameState()
                        generator = TetriminoGenerator()
                        collision_detector = CollisionDetector(game_state)
                        movement_controller = MovementController(game_state, collision_detector)
                        renderer = UIRenderer(screen, game_state)
                        game_state.next_piece = generator.generateNext()
                        game_state.active_piece = generator.generateNext()

        if game_state.status == 'Playing':
            if fall_timer >= fall_speed:
                moved = movement_controller.moveDown()
                if not moved:
                    collision_detector.resolveCollision()
                fall_timer = 0
                # Increase speed based on level
                fall_speed = max(0.1, 0.5 - (game_state.level - 1) * level_speed_increase)

        renderer.render()

if __name__ == "__main__":
    main()