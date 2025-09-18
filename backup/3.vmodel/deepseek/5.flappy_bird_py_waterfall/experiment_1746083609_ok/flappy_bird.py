# flappy_bird.py
import pygame
import random
import sys
import os

# Initialize pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRAVITY = 0.5
FLAP_STRENGTH = -10
PIPE_GAP = 200
PIPE_FREQUENCY = 1500  # milliseconds
SCROLL_SPEED = 3
GROUND_HEIGHT = 100
MAX_VELOCITY = 10

class Bird:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.velocity = 0
        self.gravity = GRAVITY
        self.flap_strength = FLAP_STRENGTH
        self.animation_frames = []
        self.current_frame = 0
        self.animation_counter = 0
        self.animation_speed = 5
        self.load_animation_frames()
        self.image = self.animation_frames[0]
        self.mask = pygame.mask.from_surface(self.image)
        
    def load_animation_frames(self):
        # Create simple colored frames for animation
        colors = [(255, 255, 0), (255, 200, 0), (255, 150, 0)]
        for color in colors:
            frame = pygame.Surface((40, 30), pygame.SRCALPHA)
            pygame.draw.circle(frame, color, (20, 15), 15)
            pygame.draw.polygon(frame, color, [(20, 5), (35, 15), (20, 25)])
            self.animation_frames.append(frame)
    
    def update(self):
        # Apply gravity
        self.velocity += self.gravity
        if self.velocity > MAX_VELOCITY:
            self.velocity = MAX_VELOCITY
        self.y += self.velocity
        
        # Animate
        self.animation_counter += 1
        if self.animation_counter >= self.animation_speed:
            self.animation_counter = 0
            self.current_frame = (self.current_frame + 1) % len(self.animation_frames)
            self.image = self.animation_frames[self.current_frame]
            self.mask = pygame.mask.from_surface(self.image)
    
    def flap(self):
        self.velocity = self.flap_strength
    
    def get_mask(self):
        return self.mask
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, 40, 30)

class Pipe:
    def __init__(self, x, gap_y):
        self.x = x
        self.width = 80
        self.gap_y = gap_y
        self.top_height = gap_y - PIPE_GAP // 2
        self.bottom_height = SCREEN_HEIGHT - gap_y - PIPE_GAP // 2 - GROUND_HEIGHT
        self.passed = False
        
        # Create pipe surfaces
        self.top_pipe = pygame.Surface((self.width, self.top_height), pygame.SRCALPHA)
        self.bottom_pipe = pygame.Surface((self.width, self.bottom_height), pygame.SRCALPHA)
        
        # Color pipes green
        self.top_pipe.fill((0, 200, 0))
        self.bottom_pipe.fill((0, 200, 0))
        
        # Add pipe edges
        pygame.draw.rect(self.top_pipe, (0, 150, 0), (0, 0, self.width + 10, 20), border_radius=5)
        pygame.draw.rect(self.bottom_pipe, (0, 150, 0), (0, self.bottom_height - 20, self.width + 10, 20), border_radius=5)
        
        self.mask_top = pygame.mask.from_surface(self.top_pipe)
        self.mask_bottom = pygame.mask.from_surface(self.bottom_pipe)
    
    def update(self, scroll_speed):
        self.x -= scroll_speed
    
    def get_rect_top(self):
        return pygame.Rect(self.x, 0, self.width, self.top_height)
    
    def get_rect_bottom(self):
        return pygame.Rect(self.x, SCREEN_HEIGHT - self.bottom_height - GROUND_HEIGHT, 
                          self.width, self.bottom_height)

class PipeGenerator:
    def __init__(self):
        self.pipes = []
        self.pipe_gap = PIPE_GAP
        self.scroll_speed = SCROLL_SPEED
        self.last_pipe = pygame.time.get_ticks()
        self.spawn_timer = 0
    
    def update(self):
        current_time = pygame.time.get_ticks()
        
        # Generate new pipes
        if current_time - self.last_pipe > PIPE_FREQUENCY:
            gap_y = random.randint(150, SCREEN_HEIGHT - GROUND_HEIGHT - 150)
            self.pipes.append(Pipe(SCREEN_WIDTH, gap_y))
            self.last_pipe = current_time
        
        # Move pipes and remove off-screen pipes
        for pipe in self.pipes[:]:
            pipe.update(self.scroll_speed)
            if pipe.x < -pipe.width:
                self.pipes.remove(pipe)
    
    def increase_difficulty(self):
        self.scroll_speed += 0.1
        if self.pipe_gap > 120:
            self.pipe_gap -= 2
    
    def reset(self):
        self.pipes = []
        self.pipe_gap = PIPE_GAP
        self.scroll_speed = SCROLL_SPEED
        self.last_pipe = pygame.time.get_ticks()

class CollisionDetector:
    @staticmethod
    def check_collision(bird, pipes, ground):
        # Check ground collision
        if bird.y + 30 >= SCREEN_HEIGHT - GROUND_HEIGHT:
            return True
        
        # Check pipe collisions
        for pipe in pipes:
            if CollisionDetector.pixel_perfect_collision(bird, pipe):
                return True
        
        return False
    
    @staticmethod
    def pixel_perfect_collision(bird, pipe):
        # Get masks
        bird_mask = bird.get_mask()
        top_pipe_mask = pipe.mask_top
        bottom_pipe_mask = pipe.mask_bottom
        
        # Calculate offsets
        top_offset = (pipe.x - bird.x, 0 - bird.y)
        bottom_offset = (pipe.x - bird.x, SCREEN_HEIGHT - pipe.bottom_height - GROUND_HEIGHT - bird.y)
        
        # Check for overlaps
        top_overlap = bird_mask.overlap(top_pipe_mask, top_offset)
        bottom_overlap = bird_mask.overlap(bottom_pipe_mask, bottom_offset)
        
        return top_overlap or bottom_overlap

class ScoreManager:
    def __init__(self):
        self.score = 0
        self.high_score = 0
    
    def increment_score(self, pipes, bird):
        for pipe in pipes:
            if pipe.x + 80 < bird.x and not pipe.passed:
                pipe.passed = True
                self.score += 1
                if self.score > self.high_score:
                    self.high_score = self.score
                return True
        return False
    
    def reset(self):
        self.score = 0

class UIRenderer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont('Arial', 30)
        self.bg_color = (100, 180, 255)
        self.ground_color = (200, 150, 50)
        
        # Create simple start and game over screens
        self.start_screen_img = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.start_screen_img.fill((0, 0, 0, 128))
        text = self.font.render("Press SPACE to Start", True, (255, 255, 255))
        self.start_screen_img.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//2))
        
        self.game_over_img = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.game_over_img.fill((0, 0, 0, 128))
        text = self.font.render("Game Over - Press SPACE to Restart", True, (255, 255, 255))
        self.game_over_img.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//2))
    
    def render(self, bird, pipes, score_manager, game_state):
        # Draw background
        self.screen.fill(self.bg_color)
        
        # Draw pipes
        for pipe in pipes:
            self.screen.blit(pipe.top_pipe, (pipe.x, 0))
            self.screen.blit(pipe.bottom_pipe, (pipe.x, SCREEN_HEIGHT - pipe.bottom_height - GROUND_HEIGHT))
        
        # Draw ground
        pygame.draw.rect(self.screen, self.ground_color, 
                         (0, SCREEN_HEIGHT - GROUND_HEIGHT, SCREEN_WIDTH, GROUND_HEIGHT))
        
        # Draw bird
        rotated_bird = pygame.transform.rotate(bird.image, -bird.velocity * 2)
        self.screen.blit(rotated_bird, (bird.x, bird.y))
        
        # Draw score
        self.draw_score(score_manager.score)
        
        # Draw appropriate screen based on game state
        if game_state == "start":
            self.draw_start_screen()
        elif game_state == "game_over":
            self.draw_game_over_screen(score_manager.high_score)
    
    def draw_score(self, score):
        score_text = self.font.render(f"Score: {score}", True, (255, 255, 255))
        self.screen.blit(score_text, (20, 20))
    
    def draw_start_screen(self):
        self.screen.blit(self.start_screen_img, (0, 0))
    
    def draw_game_over_screen(self, high_score):
        self.screen.blit(self.game_over_img, (0, 0))
        high_score_text = self.font.render(f"High Score: {high_score}", True, (255, 255, 255))
        self.screen.blit(high_score_text, (SCREEN_WIDTH//2 - high_score_text.get_width()//2, SCREEN_HEIGHT//2 + 50))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Flappy Bird")
        self.clock = pygame.time.Clock()
        self.running = True
        self.current_state = "start"  # start, playing, game_over
        
        # Initialize game components
        self.bird = Bird(200, SCREEN_HEIGHT // 2)
        self.pipe_manager = PipeGenerator()
        self.collision_system = CollisionDetector()
        self.score_manager = ScoreManager()
        self.ui_renderer = UIRenderer(self.screen)
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(60)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.current_state == "start":
                        self.change_state("playing")
                    elif self.current_state == "playing":
                        self.bird.flap()
                    elif self.current_state == "game_over":
                        self.reset_game()
                        self.change_state("playing")
    
    def update(self):
        if self.current_state == "playing":
            # Update bird
            self.bird.update()
            
            # Update pipes
            self.pipe_manager.update()
            
            # Check for collisions
            if self.collision_system.check_collision(self.bird, self.pipe_manager.pipes, SCREEN_HEIGHT - GROUND_HEIGHT):
                self.change_state("game_over")
            
            # Update score
            if self.score_manager.increment_score(self.pipe_manager.pipes, self.bird):
                self.pipe_manager.increase_difficulty()
    
    def render(self):
        self.ui_renderer.render(self.bird, self.pipe_manager.pipes, self.score_manager, self.current_state)
        pygame.display.update()
    
    def change_state(self, new_state):
        self.current_state = new_state
    
    def reset_game(self):
        self.bird = Bird(200, SCREEN_HEIGHT // 2)
        self.pipe_manager.reset()
        self.score_manager.reset()

def main():
    game = Game()
    game.run()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()