import pygame
import sys
from config import Config
from pygame.math import Vector2
from utils import load_high_score, save_high_score

class Bird:
    def __init__(self, assets):
        self.frames = assets['bird']
        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect(center=(Config.SCREEN_WIDTH//4, Config.SCREEN_HEIGHT//2))
        self.velocity = 0
        self.animation_time = 0
        self.mask = pygame.mask.from_surface(self.image)

    def flap(self):
        self.velocity = -Config.FLAP_STRENGTH

    def update(self, dt):
        # Physics
        self.velocity += Config.GRAVITY * dt
        self.rect.y += self.velocity
        
        # Animation
        self.animation_time += dt
        if self.animation_time >= Config.ANIMATION_FRAME_TIME:
            self.animation_time = 0
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.image = self.frames[self.frame_index]

    def get_mask(self):
        return self.mask

class PipesManager:
    def __init__(self):
        self.pipes = []
        self.scroll_speed = Config.BASE_SCROLL_SPEED
        self.gap_size = Config.BASE_GAP_SIZE
        self.last_pipe_x = Config.SCREEN_WIDTH

    def generate_pipe(self):
        gap_y = Config.GROUND_HEIGHT + Config.MIN_PIPE_HEIGHT + \
               (Config.SCREEN_HEIGHT - Config.GROUND_HEIGHT - 2*Config.MIN_PIPE_HEIGHT - self.gap_size) * pygame.math.clamp(pygame.math.Vector2().random().y, 0.2, 0.8)
        
        top_pipe = pygame.Rect(self.last_pipe_x, 0, 
                             Config.PIPE_WIDTH, gap_y - self.gap_size//2)
        bottom_pipe = pygame.Rect(self.last_pipe_x, gap_y + self.gap_size//2,
                                Config.PIPE_WIDTH, Config.SCREEN_HEIGHT - gap_y - self.gap_size//2 - Config.GROUND_HEIGHT)
        
        self.pipes.extend([top_pipe, bottom_pipe])
        self.last_pipe_x += Config.PIPE_SPACING

    def update(self, dt):
        self.scroll_speed = Config.BASE_SCROLL_SPEED + (Config.SCROLL_SPEED_INCREASE * (Game.instance.score // 10))
        
        # Move pipes
        for pipe in self.pipes:
            pipe.x -= self.scroll_speed * dt
            
        # Remove off-screen pipes
        self.pipes = [pipe for pipe in self.pipes if pipe.right > 0]
        
        # Generate new pipes
        if self.last_pipe_x > Config.SCREEN_WIDTH - Config.PIPE_SPACING:
            self.generate_pipe()

    def reset(self):
        self.pipes = []
        self.last_pipe_x = Config.SCREEN_WIDTH
        self.scroll_speed = Config.BASE_SCROLL_SPEED

class PhysicsEngine:
    @staticmethod
    def apply_gravity(obj, dt):
        obj.velocity += Config.GRAVITY * dt
        obj.rect.y += obj.velocity

    @staticmethod
    def check_collision(obj1, obj2_list):
        for obj2 in obj2_list:
            if obj1.rect.colliderect(obj2):
                return True
        return False

class UIManager:
    def __init__(self, screen, assets):
        self.screen = screen
        self.assets = assets
        self.backgrounds = [self.assets['bg1'], self.assets['bg2'], self.assets['bg3']]
        self.bg_pos = [0, 0, 0]
        self.font = pygame.font.Font(None, 32)
        self.high_score = load_high_score()

    def draw_background(self):
        for i, bg in enumerate(self.backgrounds):
            speed = (i+1) * 0.5
            self.bg_pos[i] -= speed
            if self.bg_pos[i] <= -bg.get_width():
                self.bg_pos[i] = 0
            self.screen.blit(bg, (self.bg_pos[i], 0))
            self.screen.blit(bg, (self.bg_pos[i] + bg.get_width(), 0))

    def draw_start_screen(self):
        title_font = pygame.font.Font(None, 72)
        text = title_font.render("Flappy Bird", True, Config.COLORS['white'])
        self.screen.blit(text, (Config.SCREEN_WIDTH//2 - text.get_width()//2, 100))
        
        instr_font = pygame.font.Font(None, 24)
        instr_text = instr_font.render("Press SPACE or CLICK to start", True, Config.COLORS['white'])
        self.screen.blit(instr_text, (Config.SCREEN_WIDTH//2 - instr_text.get_width()//2, 200))

    def draw_game_over(self, score):
        # Dark overlay
        overlay = pygame.Surface((Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0,0))
        
        # Game over box
        box_width = 300
        box_height = 200
        box_rect = pygame.Rect((Config.SCREEN_WIDTH - box_width)//2, (Config.SCREEN_HEIGHT - box_height)//2, 
                              box_width, box_height)
        pygame.draw.rect(self.screen, Config.COLORS['gray'], box_rect, border_radius=10)
        
        # Score text
        score_font = pygame.font.Font(None, 48)
        score_text = score_font.render(f"Score: {score}", True, Config.COLORS['white'])
        self.screen.blit(score_text, (box_rect.centerx - score_text.get_width()//2, box_rect.top + 20))
        
        # Buttons
        restart_btn = pygame.Rect(box_rect.left + 20, box_rect.top + 100, 120, 40)
        pygame.draw.rect(self.screen, Config.COLORS['green'], restart_btn, border_radius=5)
        btn_text = self.font.render("Restart", True, Config.COLORS['white'])
        self.screen.blit(btn_text, restart_btn.move(10, 10))
        
        quit_btn = pygame.Rect(box_rect.right - 140, box_rect.top + 100, 120, 40)
        pygame.draw.rect(self.screen, Config.COLORS['red'], quit_btn, border_radius=5)
        btn_text = self.font.render("Quit", True, Config.COLORS['white'])
        self.screen.blit(btn_text, quit_btn.move(10, 10))
        
        return restart_btn, quit_btn

    def update_score(self, score):
        text = self.font.render(f"Score: {score}", True, Config.COLORS['white'])
        self.screen.blit(text, (10, 10))
        if score > self.high_score:
            self.high_score = score
            save_high_score(score)

class SoundManager:
    def __init__(self, assets):
        self.sounds = assets['sounds']
        pygame.mixer.music.load(Config.BACKGROUND_MUSIC)
        pygame.mixer.music.play(-1)

    def play_sound(self, name):
        if name in self.sounds:
            self.sounds[name].play()

class Game:
    instance = None
    
    def __init__(self, screen, assets, clock):
        Game.instance = self
        self.screen = screen
        self.assets = assets
        self.clock = clock
        self.state = "START"
        self.score = 0
        self.bird = Bird(assets)
        self.pipes_manager = PipesManager()
        self.physics = PhysicsEngine()
        self.ui = UIManager(screen, assets)
        self.sound = SoundManager(assets)
        self.buttons = None

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
                if self.state == "START":
                    self.state = "PLAYING"
                    self.bird.flap()
                elif self.state == "PLAYING":
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                        self.bird.flap()
                        self.sound.play_sound('wing')
                elif self.state == "GAME_OVER":
                    mouse_pos = pygame.mouse.get_pos()
                    if self.buttons[0].collidepoint(mouse_pos):
                        self.reset_game()
                    elif self.buttons[1].collidepoint(mouse_pos):
                        pygame.quit()
                        sys.exit()

    def reset_game(self):
        self.state = "START"
        self.score = 0
        self.bird = Bird(self.assets)
        self.pipes_manager.reset()

    def update(self, dt):
        if self.state == "PLAYING":
            self.bird.update(dt)
            self.pipes_manager.update(dt)
            
            # Collision checks
            ground_collision = self.bird.rect.bottom >= Config.SCREEN_HEIGHT - Config.GROUND_HEIGHT
            pipe_collision = self.physics.check_collision(self.bird, self.pipes_manager.pipes)
            
            if ground_collision or pipe_collision:
                self.sound.play_sound('hit')
                self.state = "GAME_OVER"
                return
            
            # Score update
            for pipe in self.pipes_manager.pipes:
                if pipe.right < self.bird.rect.left and not hasattr(pipe, 'scored'):
                    self.score += 0.5  # Each pipe pair counts as 1 point
                    pipe.scored = True
                    self.sound.play_sound('point')

    def draw(self):
        self.ui.draw_background()
        
        # Draw pipes
        for pipe in self.pipes_manager.pipes:
            pygame.draw.rect(self.screen, Config.COLORS['green'], pipe)
        
        # Draw bird
        self.screen.blit(self.bird.image, self.bird.rect)
        
        # Draw ground
        pygame.draw.rect(self.screen, Config.COLORS['ground'], 
                        (0, Config.SCREEN_HEIGHT - Config.GROUND_HEIGHT, 
                         Config.SCREEN_WIDTH, Config.GROUND_HEIGHT))
        
        # UI elements
        if self.state == "START":
            self.ui.draw_start_screen()
        elif self.state == "PLAYING":
            self.ui.update_score(int(self.score))
        elif self.state == "GAME_OVER":
            self.buttons = self.ui.draw_game_over(int(self.score))
            
        pygame.display.flip()

    def run(self):
        while True:
            dt = self.clock.tick(60) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()