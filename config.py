import pygame

# Window
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE   # 32
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE  # 24

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (220, 50, 50)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 100, 0)
GOLD = (255, 215, 0)
GRAY = (120, 120, 120)
DARK_GRAY = (60, 60, 60)
BG_COLOR = (15, 15, 25)
HUD_COLOR = (200, 200, 200)
MENU_BG = (10, 10, 20)

# Speeds
START_SPEED = 8
MAX_SPEED = 20
SPEED_INCREMENT = 0.5
MENU_FPS = 30

# Directions
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Gameplay
FOOD_SCORE = 10
BONUS_SCORE = 50
BONUS_CHANCE = 0.15
BONUS_DURATION = 5.0
BONUS_BLINK_TIME = 2.0
OBSTACLE_INTERVAL = 5  # foods eaten between obstacle spawns

# High score file
HIGHSCORE_FILE = "highscore.dat"

# Game states
MENU = "menu"
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"
