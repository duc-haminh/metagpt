import pygame

class UI:
    @staticmethod
    def draw_start_screen(screen):
        font = pygame.font.SysFont("Arial", 50)
        title_surface = font.render("Flappy Bird", True, (255, 255, 255))
        play_surface = font.render("Press SPACE to Play", True, (255, 255, 255))
        screen.blit(title_surface, (100, 200))
        screen.blit(play_surface, (50, 300))

    @staticmethod
    def draw_game_over_screen(screen, score):
        font = pygame.font.SysFont("Arial", 50)
        game_over_surface = font.render("Game Over", True, (255, 0, 0))
        final_score_surface = font.render(f"Final Score: {score}", True, (0, 0, 0))
        restart_surface = font.render("Press R to Restart", True, (0, 0, 0))
        screen.blit(game_over_surface, (100, 200))
        screen.blit(final_score_surface, (100, 300))
        screen.blit(restart_surface, (100, 400))