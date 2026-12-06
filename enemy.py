import pygame

class Enemy:
    def __init__(self, x, y, image, speed_multiplier=1.0):
        self.image = pygame.transform.scale(image, (40, 40))
        self.width = 40
        self.height = 40

        self.x = float(x)
        self.y = float(y)

        self.rect = self.image.get_rect(topleft=(x, y))

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def move(self, dx=0, dy=0):
        self.x += dx
        self.y += dy

        self.rect.x = round(self.x)
        self.rect.y = round(self.y)



