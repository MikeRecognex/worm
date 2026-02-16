import random
import pygame
from config import *


class ObstacleManager:
    def __init__(self):
        self.blocks = set()

    def reset(self):
        self.blocks = set()

    def add_cluster(self, occupied):
        """Add a cluster of 2-4 blocks, avoiding occupied positions."""
        all_cells = set(
            (x, y) for x in range(2, GRID_WIDTH - 2) for y in range(2, GRID_HEIGHT - 2)
        )
        free = all_cells - occupied - self.blocks
        if not free:
            return

        seed = random.choice(list(free))
        cluster = {seed}
        neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        cluster_size = random.randint(2, 4)

        for _ in range(cluster_size - 1):
            candidates = []
            for bx, by in cluster:
                for dx, dy in neighbors:
                    nx, ny = bx + dx, by + dy
                    pos = (nx, ny)
                    if (pos not in cluster and pos not in occupied
                            and pos not in self.blocks
                            and 1 <= nx < GRID_WIDTH - 1
                            and 1 <= ny < GRID_HEIGHT - 1):
                        candidates.append(pos)
            if candidates:
                cluster.add(random.choice(candidates))

        self.blocks.update(cluster)

    def check_collision(self, pos):
        return pos in self.blocks

    def draw(self, surface):
        for gx, gy in self.blocks:
            rect = pygame.Rect(gx * GRID_SIZE, gy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(surface, GRAY, rect)
            pygame.draw.rect(surface, DARK_GRAY, rect, 1)
