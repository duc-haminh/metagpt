# snake_game.py
import pygame
import random
import sys
from enum import Enum, IntEnum

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 600
GRID_SIZE = 20
CELL_SIZE = SCREEN_WIDTH // GRID_SIZE
FPS = 10

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
RED = (255, 0, 0)
GRID_COLOR = (50, 50, 50)

# Enums
class Direction(IntEnum):
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3

class GameStatus(Enum):
    RUNNING = 0
    PAUSED = 1
    GAME_OVER = 2

class CollisionType(Enum):
    NONE = 0
    WALL = 1
    SELF = 2
    FOOD = 3

class Snake:
    def __init__(self):
        self.body = [(GRID_SIZE // 2, GRID_SIZE // 2)]
        self.direction = Direction.RIGHT
        self.color = GREEN
        self.body_color = DARK_GREEN
        self.growing = False

    def move(self):
        head_x, head_y = self.body[0]
        
        if self.direction == Direction.UP:
            new_head = (head_x, head_y - 1)
        elif self.direction == Direction.DOWN:
            new_head = (head_x, head_y + 1)
        elif self.direction == Direction.LEFT:
            new_head = (head_x - 1, head_y)
        elif self.direction == Direction.RIGHT:
            new_head = (head_x + 1, head_y)
        
        self.body.insert(0, new_head)
        if not self.growing:
            self.body.pop()
        else:
            self.growing = False

    def grow(self):
        self.growing = True

    def change_direction(self, new_direction):
        if (new_direction == Direction.UP and self.direction != Direction.DOWN) or \
           (new_direction == Direction.DOWN and self.direction != Direction.UP) or \
           (new_direction == Direction.LEFT and self.direction != Direction.RIGHT) or \
           (new_direction == Direction.RIGHT and self.direction != Direction.LEFT):
            self.direction = new_direction

    def check_self_collision(self):
        return self.body[0] in self.body[1:]

class Food:
    def __init__(self, snake_body):
        self.position = (0, 0)
        self.color = RED
        self.special = False
        self.generate(snake_body)

    def generate(self, snake_body):
        while True:
            self.position = (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))
            if self.position not in snake_body:
                break

class GameState:
    def __init__(self):
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0
        self.game_status = GameStatus.RUNNING
        self.speed = FPS
        self.grid_size = GRID_SIZE
        self.cell_size = CELL_SIZE

    def update_snake(self):
        self.snake.move()

    def generate_food(self):
        self.food.generate(self.snake.body)

    def check_collision(self):
        head = self.snake.body[0]
        
        # Check food collision
        if head == self.food.position:
            return CollisionType.FOOD
        
        # Check wall collision
        if head[0] < 0 or head[0] >= self.grid_size or head[1] < 0 or head[1] >= self.grid_size:
            return CollisionType.WALL
        
        # Check self collision
        if head in self.snake.body[1:]:
            return CollisionType.SELF
        
        return CollisionType.NONE

    def increase_score(self):
        self.score += 10
        if self.score % 50 == 0:
            self.speed += 1

    def change_speed(self):
        self.speed = FPS + (self.score // 50)

class Renderer:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Snake Game')
        self.font = pygame.font.SysFont('Arial', 20)
        self.bg_color = BLACK
        self.grid_color = GRID_COLOR

    def draw_snake(self, snake):
        for i, segment in enumerate(snake.body):
            color = snake.color if i == 0 else snake.body_color
            rect = pygame.Rect(segment[0] * CELL_SIZE, segment[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 1)  # Border

    def draw_food(self, food):
        rect = pygame.Rect(food.position[0] * CELL_SIZE, food.position[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, food.color, rect)
        pygame.draw.rect(self.screen, BLACK, rect, 1)  # Border

    def draw_score(self, score):
        text = self.font.render(f'Score: {score}', True, WHITE)
        self.screen.blit(text, (SCREEN_WIDTH - text.get_width() - 10, 10))

    def draw_game_status(self, game_status):
        if game_status == GameStatus.PAUSED:
            text = self.font.render('PAUSED', True, WHITE)
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 
                                    SCREEN_HEIGHT // 2 - text.get_height() // 2))
        elif game_status == GameStatus.GAME_OVER:
            text = self.font.render('GAME OVER', True, RED)
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 
                                    SCREEN_HEIGHT // 2 - text.get_height() // 2))

    def draw_grid(self):
        for x in range(0, SCREEN_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, self.grid_color, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, self.grid_color, (0, y), (SCREEN_WIDTH, y))

class GameEngine:
    def __init__(self):
        self.game_state = GameState()
        self.renderer = Renderer()
        self.clock = pygame.time.Clock()
        self.fps = FPS
        self.running = True

    def run(self):
        while self.running:
            self.process_input()
            self.update()
            self.render()
            self.clock.tick(self.game_state.speed)

    def process_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and self.game_state.snake.direction != Direction.DOWN:
                    self.game_state.snake.change_direction(Direction.UP)
                elif event.key == pygame.K_DOWN and self.game_state.snake.direction != Direction.UP:
                    self.game_state.snake.change_direction(Direction.DOWN)
                elif event.key == pygame.K_LEFT and self.game_state.snake.direction != Direction.RIGHT:
                    self.game_state.snake.change_direction(Direction.LEFT)
                elif event.key == pygame.K_RIGHT and self.game_state.snake.direction != Direction.LEFT:
                    self.game_state.snake.change_direction(Direction.RIGHT)
                elif event.key == pygame.K_SPACE:
                    if self.game_state.game_status == GameStatus.RUNNING:
                        self.game_state.game_status = GameStatus.PAUSED
                    elif self.game_state.game_status == GameStatus.PAUSED:
                        self.game_state.game_status = GameStatus.RUNNING
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_r and self.game_state.game_status == GameStatus.GAME_OVER:
                    self.__init__()  # Reset game

    def update(self):
        if self.game_state.game_status != GameStatus.RUNNING:
            return

        self.game_state.update_snake()
        collision = self.game_state.check_collision()

        if collision == CollisionType.FOOD:
            self.game_state.increase_score()
            self.game_state.snake.grow()
            self.game_state.generate_food()
            self.game_state.change_speed()
        elif collision in [CollisionType.WALL, CollisionType.SELF]:
            self.game_state.game_status = GameStatus.GAME_OVER

    def render(self):
        self.renderer.screen.fill(self.renderer.bg_color)
        self.renderer.draw_grid()
        self.renderer.draw_snake(self.game_state.snake)
        self.renderer.draw_food(self.game_state.food)
        self.renderer.draw_score(self.game_state.score)
        self.renderer.draw_game_status(self.game_state.game_status)
        pygame.display.update()

def main():
    game = GameEngine()
    game.run()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()