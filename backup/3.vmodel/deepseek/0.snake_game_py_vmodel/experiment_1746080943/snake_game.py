# snake_game.py
import pygame
import random
import sys
from enum import Enum

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
BLOCK_SIZE = 20
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

# Directions
class Direction(Enum):
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3

# Game States
class GameState(Enum):
    START = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3

class Snake:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.body = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = Direction.RIGHT
        self.block_size = BLOCK_SIZE
        self.color = GREEN
        self.grow_next_move = False
        
    def move(self):
        head_x, head_y = self.body[0]
        
        if self.direction == Direction.UP:
            new_head = (head_x, head_y - self.block_size)
        elif self.direction == Direction.DOWN:
            new_head = (head_x, head_y + self.block_size)
        elif self.direction == Direction.LEFT:
            new_head = (head_x - self.block_size, head_y)
        elif self.direction == Direction.RIGHT:
            new_head = (head_x + self.block_size, head_y)
            
        self.body.insert(0, new_head)
        
        if self.grow_next_move:
            self.grow_next_move = False
        else:
            self.body.pop()
    
    def grow(self):
        self.grow_next_move = True
    
    def change_direction(self, new_direction):
        # Prevent reversing direction
        if (new_direction == Direction.UP and self.direction != Direction.DOWN) or \
           (new_direction == Direction.DOWN and self.direction != Direction.UP) or \
           (new_direction == Direction.LEFT and self.direction != Direction.RIGHT) or \
           (new_direction == Direction.RIGHT and self.direction != Direction.LEFT):
            self.direction = new_direction
    
    def check_collision(self):
        # Check wall collision
        head_x, head_y = self.body[0]
        if head_x < 0 or head_x >= SCREEN_WIDTH or head_y < 0 or head_y >= SCREEN_HEIGHT:
            return True
        
        # Check self collision
        if self.body[0] in self.body[1:]:
            return True
            
        return False
    
    def draw(self, surface):
        for segment in self.body:
            pygame.draw.rect(surface, self.color, (segment[0], segment[1], self.block_size, self.block_size))
            pygame.draw.rect(surface, BLACK, (segment[0], segment[1], self.block_size, self.block_size), 1)

class Food:
    def __init__(self, snake_body):
        self.block_size = BLOCK_SIZE
        self.color = RED
        self.position = (0, 0)
        self.spawn(snake_body)
        
    def spawn(self, snake_body):
        valid_position = False
        while not valid_position:
            x = random.randint(0, (SCREEN_WIDTH - self.block_size) // self.block_size) * self.block_size
            y = random.randint(0, (SCREEN_HEIGHT - self.block_size) // self.block_size) * self.block_size
            self.position = (x, y)
            
            # Make sure food doesn't spawn on snake
            valid_position = self.position not in snake_body
    
    def draw(self, surface):
        pygame.draw.rect(surface, self.color, (self.position[0], self.position[1], self.block_size, self.block_size))
        pygame.draw.rect(surface, BLACK, (self.position[0], self.position[1], self.block_size, self.block_size), 1)

class UI:
    def __init__(self):
        self.score_font = pygame.font.SysFont('Arial', 24)
        self.message_font = pygame.font.SysFont('Arial', 36)
        
    def render_score(self, surface, score):
        score_text = self.score_font.render(f"Score: {score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 20))
        surface.blit(score_text, score_rect)
    
    def render_game_state(self, surface, state):
        if state == GameState.START:
            message = self.message_font.render("Press SPACE to Start", True, WHITE)
        elif state == GameState.PAUSED:
            message = self.message_font.render("PAUSED - Press ESC to Resume", True, WHITE)
        elif state == GameState.GAME_OVER:
            message = self.message_font.render("GAME OVER - Press SPACE to Restart", True, WHITE)
        else:
            return
            
        message_rect = message.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        surface.blit(message, message_rect)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake Game")
        self.clock = pygame.time.Clock()
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.ui = UI()
        self.score = 0
        self.state = GameState.START
        self.base_speed = FPS
        self.current_speed = self.base_speed
        
    def reset(self):
        self.snake.reset()
        self.food.spawn(self.snake.body)
        self.score = 0
        self.current_speed = self.base_speed
        self.state = GameState.PLAYING
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.PLAYING:
                    if event.key == pygame.K_UP:
                        self.snake.change_direction(Direction.UP)
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction(Direction.DOWN)
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction(Direction.LEFT)
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction(Direction.RIGHT)
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                
                elif self.state == GameState.PAUSED and event.key == pygame.K_ESCAPE:
                    self.state = GameState.PLAYING
                
                elif (self.state == GameState.START or self.state == GameState.GAME_OVER) and event.key == pygame.K_SPACE:
                    self.reset()
    
    def update(self):
        if self.state != GameState.PLAYING:
            return
            
        self.snake.move()
        
        # Check food collision
        if self.snake.body[0] == self.food.position:
            self.snake.grow()
            self.food.spawn(self.snake.body)
            self.score += 10
            
            # Increase speed every 100 points (1% per 100 points)
            if self.score % 100 == 0:
                self.current_speed = min(self.base_speed * 1.01, FPS * 2)  # Cap at double speed
        
        # Check collisions
        if self.snake.check_collision():
            self.state = GameState.GAME_OVER
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw game elements
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        
        # Draw UI
        self.ui.render_score(self.screen, self.score)
        self.ui.render_game_state(self.screen, self.state)
        
        pygame.display.update()
    
    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            
            # Adjust speed based on score
            self.clock.tick(self.current_speed)

if __name__ == "__main__":
    game = Game()
    game.run()