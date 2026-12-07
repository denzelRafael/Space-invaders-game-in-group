import pygame
import random
from enemy import Enemy
from enemy_bullet import EnemyBullet
pygame.init()
shoot_sound = pygame.mixer.Sound("sounds/shoot.wav.wav")
explosion_sound = pygame.mixer.Sound("sounds/explosion.wav.mp3")
player_hit_sound = pygame.mixer.Sound("sounds/player_hit.wav.ogg")
game_over_sound = pygame.mixer.Sound("sounds/game_over.wav.wav")


shoot_sound.set_volume(0.5)
explosion_sound.set_volume(0.5)
player_hit_sound.set_volume(0.5)
game_over_sound.set_volume(0.5)
score = 0
game_over_text = pygame.font.SysFont(None, 72).render("Game Over! Press R to Restart", True, (255, 0, 0))
# Game window
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Space Invaders")



clock = pygame.time.Clock()


# -------------------------
# PLAYER SETTINGS
# -------------------------

player = pygame.Rect(375, 530, 50, 30)
#Set player speed 
player_speed = 8

player_image = pygame.image.load("images/Space_invaders.character.png")
player_image = pygame.transform.scale(player_image, (50, 30))

# shield image
shield_image = pygame.image.load("images/shield.png")
shield_image = pygame.transform.scale(shield_image, (80, 60))

# Player bullets
bullets = []
bullet_speed = 8
shoot_delay = 700
last_shot = pygame.time.get_ticks()
walls = [
    {"rect": pygame.Rect(96, 350, 80, 30), "hp": 10, "max_hp": 10},
    {"rect": pygame.Rect(272, 350, 80, 30), "hp": 10, "max_hp": 10},
    {"rect": pygame.Rect(448, 350, 80, 30), "hp": 10, "max_hp": 10},
    {"rect": pygame.Rect(624, 350, 80, 30), "hp": 10, "max_hp": 10}
]

# Player lives
lives = 3
last_player_hit = -1000
hit_cooldown = 1000

font = pygame.font.SysFont(None, 36)

# -------------------------
# ENEMY SETTINGS
# -------------------------

alien_images = [
    pygame.image.load("images/alien 1 transparent.png"),
    pygame.image.load("images/alien 2 transparent.png"),
    pygame.image.load("images/alien 3 transparent.png")
]

enemies = []
enemy_bullets = []
# WAVE SETTINGS
wave = 1
speed_multiplier = 1.0
# ENEMY FORMATION MOVEMENT
enemy_direction = 1
enemy_speed = 1
enemy_drop = 20

# CREATE ENEMY FORMATION
def create_enemies(speed_multiplier):

    new_enemies = []

    for row in range(5):
        for col in range(7):

            x = 190 + col * 60
            y = 40 + row * 50

            image = alien_images[row % len(alien_images)]

            enemy = Enemy(x, y, image, speed_multiplier)
            enemy.row = row # Store the row index in the enemy object
            enemy.points = [10, 10, 20, 20, 30] [row]  # Assign points based on the row
            new_enemies.append(enemy)

    return new_enemies


# Create first wave
enemies = create_enemies(speed_multiplier)



# Enemy shooting
last_shot_time = pygame.time.get_ticks()
shot_delay = 800

# -------------------------
# MAIN GAME LOOP
# -------------------------
game_over = False
running = True

while running:

    current_time = pygame.time.get_ticks()

    screen.fill((0, 0, 0))

    for wall in walls:
        fraction = wall["hp"] / wall["max_hp"]
        new_height = max(1, int(60 * fraction))
        shield_small = pygame.transform.scale(shield_image, (80, new_height))
        screen.blit(shield_small, (wall["rect"].x, wall["rect"].y + 60 - new_height))

   
    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
         if event.key == pygame.K_r and game_over is True:
         # Reset game state
          game_over = False
          lives = 3
          score = 0
          wave = 1
          speed_multiplier = 1.0
          player.x = 375
          player.y = 530
          walls = [
              {"rect": pygame.Rect(96, 350, 80, 30), "hp": 10, "max_hp": 10},
              {"rect": pygame.Rect(272, 350, 80, 30), "hp": 10, "max_hp": 10},
              {"rect": pygame.Rect(624, 350, 80, 30), "hp": 10, "max_hp": 10},
              {"rect": pygame.Rect(448, 350, 80, 30), "hp": 10, "max_hp": 10}
          ]
          enemy_direction = 1
          last_shot_time = pygame.time.get_ticks()
          last_player_hit = -1000
          last_shot = pygame.time.get_ticks()
          enemies = create_enemies(speed_multiplier)
          bullets.clear()
          enemy_bullets.clear()

    # -------------------------
    # PLAYER SHOOTING
    # -------------------------
    if not game_over:
     keys = pygame.key.get_pressed()
     if keys[pygame.K_SPACE] and current_time - last_shot > shoot_delay:

        bullet = pygame.Rect(
            player.centerx - 2,
            player.top,
            5,
            10
        )

        bullets.append(bullet)
        shoot_sound.play() # Play shooting sound
        last_shot = current_time

    # Move player bullets
    if not game_over:
     for bullet in bullets[:]:
        bullet.y -= bullet_speed

        for wall in walls[:]:
            if bullet.colliderect(wall["rect"]):
                wall["hp"] -= 1
                if wall["hp"] <= 0:
                    walls.remove(wall)
                bullets.remove(bullet)  
                break

        if bullet in bullets:
            pygame.draw.rect(screen, (255, 255, 255), bullet)

            if bullet.bottom < 0:
                bullets.remove(bullet)


            
    
    # -------------------------
    # PLAYER MOVEMENT
    # -------------------------
    if not game_over:
     keys = pygame.key.get_pressed()
     if keys[pygame.K_LEFT]:
        player.x -= player_speed
        player.x = max(player.x, 0) # Minimum player position 
     if keys[pygame.K_RIGHT]:
        player.x += player_speed
        player.x = min(player.x, 750) # Maximum player position


    # Draw player
    screen.blit(player_image, player)

    
    # -------------------------
    # ENEMY MOVEMENT
    # -------------------------

    # ENEMY FORMATION MOVEMENT
    move_amount = enemy_speed * speed_multiplier

    if not game_over:
        if enemy_direction == 1:

            if any(enemy.rect.right + move_amount >= 800 for enemy in enemies):
                enemy_direction = -1

                for enemy in enemies:
                    enemy.move(0, enemy_drop)

            else:
                for enemy in enemies:
                    enemy.move(move_amount, 0)

        else:

            if any(enemy.rect.left - move_amount <= 0 for enemy in enemies):
                enemy_direction = 1

                for enemy in enemies:
                    enemy.move(0, enemy_drop)

            else:
                for enemy in enemies:
                    enemy.move(-move_amount, 0)


    # Draw enemies
    if not game_over:
     for enemy in enemies:
        enemy.draw(screen)

# ENEMY REACHES PLAYER / BOTTOM OF SCREEN
    if not game_over:
       for enemy in enemies:
            if enemy.rect.colliderect(player) or enemy.rect.bottom >= 530:
                game_over = True
                break

   
    # CHECK IF WAVE IS COMPLETED
    if len(enemies) == 0 and not game_over:
     wave += 1
     score += 50
     speed_multiplier += 0.2
     enemy_direction = 1
     enemies = create_enemies(speed_multiplier)
     enemy_bullets.clear()
    

    # PLAYER BULLET - ENEMY COLLISION
    if not game_over:
        for bullet in bullets[:]:
            for enemy in enemies[:]:
                if bullet.colliderect(enemy.rect) and not game_over:
                    bullets.remove(bullet)
                    enemies.remove(enemy)
                    explosion_sound.play()  # Play explosion sound
                    score += enemy.points  # Add points based on the enemy's row
                    explosion_sound.play() # Play explosion sound
                    break  # Exit the inner loop to avoid modifying the list while iterating

     
    # ENEMY SHOOTING
    if enemies and current_time - last_shot_time >= shot_delay and not game_over:
        shooter = random.choice(enemies)
        bullet = EnemyBullet(shooter.rect.centerx - 2, shooter.rect.bottom)
        enemy_bullets.append(bullet)
        last_shot_time = current_time

    # ENEMY BULLET - MOVE, DRAW, COLLISION
    if not game_over:
        for bullet in enemy_bullets[:]:
            bullet.move()
            bullet.draw(screen)

            # Remove if off the bottom of the screen
            if bullet.rect.top > 600:
                enemy_bullets.remove(bullet)
                continue

            # Hit a wall
            hit_wall = False
            for wall in walls[:]:
                if bullet.rect.colliderect(wall["rect"]):
                    wall["hp"] -= 1
                    if wall["hp"] <= 0:
                        walls.remove(wall)
                    enemy_bullets.remove(bullet)
                    hit_wall = True
                    break
            if hit_wall:
                continue

            # Hit the player
            if bullet.rect.colliderect(player):
                enemy_bullets.remove(bullet)
                if current_time - last_player_hit >= hit_cooldown:
                    lives -= 1
                    player_hit_sound.play()  # Play player hit sound
                    last_player_hit = current_time
                    player.x = 375
                    if lives <= 0:
                        game_over = True
                        game_over_sound.play()  # Play game over sound

    # DISPLAY PLAYER LIVES
    lives_text = font.render(f"Lives: {lives}", True, (255, 255, 255))
    screen.blit(lives_text, (20, 15))

    # DISPLAY WAVE NUMBER
    wave_text = font.render(f"Wave: {wave}", True, (255, 255, 255))
    screen.blit(wave_text, (650, 15))

    # DISPLAY SCORE
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (350, 15))

    if game_over:
        screen.blit(game_over_text, game_over_text.get_rect(center=(400, 300)))
    pygame.display.flip()
    clock.tick(60)
    pygame.display.update()



pygame.quit()