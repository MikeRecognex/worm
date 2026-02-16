import random
import time
import pygame
from config import *


class Food:
    def __init__(self):
        self.position = (0, 0)

    def respawn(self, occupied):
        all_cells = set(
            (x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT)
        )
        free = all_cells - occupied
        if free:
            self.position = random.choice(list(free))
        else:
            # Fallback: just place somewhere
            self.position = (random.randint(0, GRID_WIDTH - 1),
                             random.randint(0, GRID_HEIGHT - 1))

    def draw(self, surface):
        gx, gy = self.position
        rect = pygame.Rect(gx * GRID_SIZE, gy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(surface, RED, rect)
        pygame.draw.rect(surface, (180, 30, 30), rect, 1)


class BonusFood:
    def __init__(self):
        self.position = None
        self.spawn_time = 0
        self.active = False

    def spawn(self, occupied):
        all_cells = set(
            (x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT)
        )
        free = all_cells - occupied
        if free:
            self.position = random.choice(list(free))
            self.spawn_time = time.time()
            self.active = True

    def update(self):
        if not self.active:
            return
        if time.time() - self.spawn_time >= BONUS_DURATION:
            self.active = False
            self.position = None

    def draw(self, surface):
        if not self.active or self.position is None:
            return
        elapsed = time.time() - self.spawn_time
        remaining = BONUS_DURATION - elapsed
        # Blink during last 2 seconds
        if remaining <= BONUS_BLINK_TIME:
            if int(elapsed * 6) % 2 == 0:
                return
        gx, gy = self.position
        rect = pygame.Rect(gx * GRID_SIZE, gy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(surface, GOLD, rect)
        pygame.draw.rect(surface, (200, 170, 0), rect, 1)
