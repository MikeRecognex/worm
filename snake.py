import pygame
from config import *


class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        cx, cy = GRID_WIDTH // 2, GRID_HEIGHT // 2
        self.body = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.grew = False

    def set_direction(self, direction):
        # Reject 180-degree reversals
        dx, dy = direction
        cx, cy = self.direction
        if (dx + cx, dy + cy) != (0, 0):
            self.next_direction = direction

    def update(self):
        self.direction = self.next_direction
        hx, hy = self.body[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)
        self.body.insert(0, new_head)
        if not self.grew:
            self.body.pop()
        self.grew = False

    def grow(self):
        self.grew = True

    def head(self):
        return self.body[0]

    def check_wall_collision(self):
        hx, hy = self.head()
        return hx < 0 or hx >= GRID_WIDTH or hy < 0 or hy >= GRID_HEIGHT

    def check_self_collision(self):
        return self.head() in self.body[1:]

    def occupied_positions(self):
        return set(self.body)

    def draw(self, surface):
        n = len(self.body)
        for i, (gx, gy) in enumerate(self.body):
            # Gradient from bright head to dark tail
            t = i / max(n - 1, 1)
            r = int(0 + t * 0)
            g = int(220 - t * 140)
            b = int(50 - t * 50)
            color = (r, g, b)
            rect = pygame.Rect(gx * GRID_SIZE, gy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, (0, max(g - 40, 0), 0), rect, 1)
