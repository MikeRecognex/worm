import sys
import os
import random
import time
import pygame
from config import *
from snake import Snake
from food import Food, BonusFood
from obstacles import ObstacleManager
from sounds import create_sounds


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("WORM")
        self.clock = pygame.time.Clock()
        self.sounds = create_sounds()
        self.font_large = pygame.font.SysFont("monospace", 48, bold=True)
        self.font_medium = pygame.font.SysFont("monospace", 24)
        self.font_small = pygame.font.SysFont("monospace", 16)

        self.snake = Snake()
        self.food = Food()
        self.bonus_food = BonusFood()
        self.obstacles = ObstacleManager()

        self.state = MENU
        self.score = 0
        self.high_score = self._load_high_score()
        self.speed = START_SPEED
        self.foods_eaten = 0
        self.death_flash_timer = 0
        self.death_flash_count = 0

    # -- High Score Persistence --

    def _score_path(self):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), HIGHSCORE_FILE)

    def _load_high_score(self):
        try:
            with open(self._score_path(), "r") as f:
                return int(f.read().strip())
        except Exception:
            return 0

    def _save_high_score(self):
        try:
            with open(self._score_path(), "w") as f:
                f.write(str(self.high_score))
        except Exception:
            pass

    # -- State Transitions --

    def _start_game(self):
        self.snake.reset()
        self.obstacles.reset()
        self.bonus_food.active = False
        self.bonus_food.position = None
        self.score = 0
        self.speed = START_SPEED
        self.foods_eaten = 0
        self.death_flash_timer = 0
        self.death_flash_count = 0
        occupied = self.snake.occupied_positions()
        self.food.respawn(occupied)
        self.state = PLAYING

    def _die(self):
        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score()
        self.sounds["death"].play()
        self.death_flash_count = 0
        self.death_flash_timer = time.time()
        self.state = GAME_OVER

    # -- Main Loop --

    def run(self):
        while True:
            if self.state == MENU:
                self._handle_menu()
                self.clock.tick(MENU_FPS)
            elif self.state == PLAYING:
                self._handle_playing()
                self.clock.tick(self.speed)
            elif self.state == PAUSED:
                self._handle_paused()
                self.clock.tick(MENU_FPS)
            elif self.state == GAME_OVER:
                self._handle_game_over()
                self.clock.tick(MENU_FPS)

    # -- Menu --

    def _handle_menu(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.sounds["menu_select"].play()
                    self._start_game()
                    return
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        self.screen.fill(MENU_BG)
        title = self.font_large.render("WORM", True, GREEN)
        self.screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 100))

        lines = [
            "Arrow keys / WASD to move",
            "P to pause",
            "ENTER to start",
            "",
            f"High Score: {self.high_score}",
        ]
        y = 220
        for line in lines:
            text = self.font_small.render(line, True, HUD_COLOR)
            self.screen.blit(text, (WINDOW_WIDTH // 2 - text.get_width() // 2, y))
            y += 28

        pygame.display.flip()

    # -- Playing --

    def _handle_playing(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.snake.set_direction(UP)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.snake.set_direction(DOWN)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    self.snake.set_direction(LEFT)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.snake.set_direction(RIGHT)
                elif event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = PAUSED
                    return

        self.snake.update()

        # Check collisions
        if self.snake.check_wall_collision() or self.snake.check_self_collision():
            self._die()
            return
        if self.obstacles.check_collision(self.snake.head()):
            self._die()
            return

        # Check food
        if self.snake.head() == self.food.position:
            self.snake.grow()
            self.score += FOOD_SCORE
            self.foods_eaten += 1
            self.speed = min(START_SPEED + self.foods_eaten * SPEED_INCREMENT, MAX_SPEED)
            self.sounds["eat"].play()

            occupied = self.snake.occupied_positions() | self.obstacles.blocks
            if self.bonus_food.active and self.bonus_food.position:
                occupied.add(self.bonus_food.position)
            self.food.respawn(occupied)

            # Spawn obstacles every OBSTACLE_INTERVAL foods
            if self.foods_eaten % OBSTACLE_INTERVAL == 0:
                self.obstacles.add_cluster(
                    self.snake.occupied_positions() | {self.food.position}
                )

            # Chance to spawn bonus food
            if not self.bonus_food.active and random.random() < BONUS_CHANCE:
                self.bonus_food.spawn(
                    self.snake.occupied_positions() | self.obstacles.blocks | {self.food.position}
                )

        # Check bonus food
        if self.bonus_food.active and self.snake.head() == self.bonus_food.position:
            self.score += BONUS_SCORE
            self.bonus_food.active = False
            self.bonus_food.position = None
            self.sounds["bonus"].play()

        self.bonus_food.update()

        # Draw
        self.screen.fill(BG_COLOR)
        self.obstacles.draw(self.screen)
        self.food.draw(self.screen)
        self.bonus_food.draw(self.screen)
        self.snake.draw(self.screen)
        self._draw_hud()
        pygame.display.flip()

    def _draw_hud(self):
        level = 1 + self.foods_eaten // OBSTACLE_INTERVAL
        score_text = self.font_small.render(f"Score: {self.score}", True, HUD_COLOR)
        speed_text = self.font_small.render(f"Speed: {self.speed:.0f}  Level: {level}", True, HUD_COLOR)
        self.screen.blit(score_text, (8, 4))
        self.screen.blit(speed_text, (WINDOW_WIDTH - speed_text.get_width() - 8, 4))

    # -- Paused --

    def _handle_paused(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = PLAYING
                    return

        # Draw game underneath
        self.screen.fill(BG_COLOR)
        self.obstacles.draw(self.screen)
        self.food.draw(self.screen)
        self.bonus_food.draw(self.screen)
        self.snake.draw(self.screen)
        self._draw_hud()

        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))

        text = self.font_large.render("PAUSED", True, WHITE)
        self.screen.blit(text, (WINDOW_WIDTH // 2 - text.get_width() // 2,
                                WINDOW_HEIGHT // 2 - text.get_height() // 2))

        hint = self.font_small.render("Press P or ESC to resume", True, HUD_COLOR)
        self.screen.blit(hint, (WINDOW_WIDTH // 2 - hint.get_width() // 2,
                                WINDOW_HEIGHT // 2 + 40))
        pygame.display.flip()

    # -- Game Over --

    def _handle_game_over(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.sounds["menu_select"].play()
                    self._start_game()
                    return
                if event.key == pygame.K_ESCAPE:
                    self.state = MENU
                    return

        # Death flash animation
        now = time.time()
        flash_on = False
        if self.death_flash_count < 3:
            elapsed = now - self.death_flash_timer
            flash_cycle = int(elapsed * 8)
            if flash_cycle > self.death_flash_count * 2 + 1:
                self.death_flash_count += 1
            flash_on = flash_cycle % 2 == 0 and self.death_flash_count < 3

        if flash_on:
            self.screen.fill((80, 0, 0))
        else:
            self.screen.fill(BG_COLOR)

        self.obstacles.draw(self.screen)
        self.food.draw(self.screen)
        self.snake.draw(self.screen)

        # Overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        title = self.font_large.render("GAME OVER", True, RED)
        self.screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 120))

        lines = [
            f"Score: {self.score}",
            f"High Score: {self.high_score}",
            "",
            "R - Restart",
            "ESC - Menu",
        ]
        y = 220
        for line in lines:
            text = self.font_medium.render(line, True, HUD_COLOR)
            self.screen.blit(text, (WINDOW_WIDTH // 2 - text.get_width() // 2, y))
            y += 36

        pygame.display.flip()


if __name__ == "__main__":
    Game().run()
