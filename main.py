import pygame
import random
import sys

pygame.init()

# --- настройки окна ---
WIDTH, HEIGHT = 650, 650
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tank versus cubes")
FPS = 60
clock = pygame.time.Clock()

# --- цвета ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 0, 0)
GREEN = (0, 200, 0)
BLUE = (0, 100, 255)
LIGHT_GRAY = (170, 170, 170)
HOVER = (220, 220, 220)

# --- параметры игры ---
PLAYER_SIZE = 50
PLAYER_SPEED = 7
ENEMY_SIZE = 50
ENEMY_SPEED = 2
BULLET_SIZE = 8
BULLET_SPEED = -10
SHOT_DELAY = 300


# --- классы ---
class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - PLAYER_SIZE // 2, HEIGHT - PLAYER_SIZE - 10, PLAYER_SIZE, PLAYER_SIZE)

    def move(self, keys):
        if keys[pygame.K_a] and self.rect.left > 0:
            self.rect.x -= PLAYER_SPEED
        if keys[pygame.K_d] and self.rect.right < WIDTH:
            self.rect.x += PLAYER_SPEED

    def draw(self):
        pygame.draw.rect(WIN, GREEN, self.rect)


class Enemy:
    def __init__(self):
        self.rect = pygame.Rect(random.randint(0, WIDTH - ENEMY_SIZE), -ENEMY_SIZE, ENEMY_SIZE, ENEMY_SIZE)

    def move(self):
        self.rect.y += ENEMY_SPEED

    def draw(self):
        pygame.draw.rect(WIN, RED, self.rect)


class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, BULLET_SIZE, BULLET_SIZE)

    def move(self):
        self.rect.y += BULLET_SPEED

    def draw(self):
        pygame.draw.rect(WIN, WHITE, self.rect)


# --- экран конца ---
def end_screen(text, score):
    font_big = pygame.font.SysFont(None, 80)
    font_small = pygame.font.SysFont(None, 40)
    end_text = font_big.render(text, True, WHITE)
    score_text = font_small.render(f"Рахунок: {score}", True, WHITE)
    restart_text = font_small.render("Натисни R щоб почати знову та ESC щоб вийти", True, WHITE)

    while True:
        WIN.fill(BLACK)
        WIN.blit(end_text, (WIDTH // 2 - end_text.get_width() // 2, HEIGHT // 2 - 100))
        WIN.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2))
        WIN.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 60))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    menu()
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


# --- сама игра ---
def game(mode="infinite", target_score=20):
    player = Player()
    enemies = []
    bullets = []
    score = 0
    lives = 5
    last_shot = 0
    enemy_timer = pygame.USEREVENT + 1
    pygame.time.set_timer(enemy_timer, 1000)
    running = True

    while running:
        clock.tick(FPS)
        WIN.fill(BLACK)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == enemy_timer:
                enemies.append(Enemy())
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e:
                    now = pygame.time.get_ticks()
                    if now - last_shot >= SHOT_DELAY:
                        bullets.append(Bullet(player.rect.centerx - BULLET_SIZE // 2, player.rect.top))
                        last_shot = now

        keys = pygame.key.get_pressed()
        player.move(keys)

        for enemy in enemies[:]:
            enemy.move()
            if enemy.rect.colliderect(player.rect):
                enemies.remove(enemy)
                lives -= 1
            elif enemy.rect.top > HEIGHT:
                enemies.remove(enemy)
                lives -= 1

        for bullet in bullets[:]:
            bullet.move()
            if bullet.rect.bottom < 0:
                bullets.remove(bullet)

        for enemy in enemies[:]:
            for bullet in bullets[:]:
                if enemy.rect.colliderect(bullet.rect):
                    enemies.remove(enemy)
                    bullets.remove(bullet)
                    score += 1
                    break

        if lives <= 0:
            end_screen("Ти програв", score)
        if mode == "score" and score >= target_score:
            end_screen("Ти переміг", score)

        player.draw()
        for enemy in enemies:
            enemy.draw()
        for bullet in bullets:
            bullet.draw()

        font = pygame.font.SysFont(None, 36)
        score_text = font.render(f"Рахунок: {score}", True, WHITE)
        lives_text = font.render(f"Життя: {lives}", True, WHITE)
        WIN.blit(score_text, (10, 10))
        WIN.blit(lives_text, (WIDTH - 120, 10))
        if mode == "score":
            target_text = font.render(f"Мета: {target_score}", True, WHITE)
            WIN.blit(target_text, (WIDTH // 2 - target_text.get_width() // 2, 10))

        pygame.display.flip()


# --- меню ---
def menu():
    font_big = pygame.font.SysFont(None, 70)
    font_small = pygame.font.SysFont(None, 40)
    slider_value = 20
    dragging = False

    while True:
        WIN.fill(BLACK)

        # Заголовок
        title = font_big.render("ТАНК ПРОТИ КУБИКІВ", True, WHITE)
        WIN.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))

        # Кнопки
        btn_width, btn_height = 300, 80
        infinite_btn = pygame.Rect(WIDTH // 2 - btn_width // 2, 200, btn_width, btn_height)
        score_btn = pygame.Rect(WIDTH // 2 - btn_width // 2, 310, btn_width, btn_height)

        mouse_pos = pygame.mouse.get_pos()
        infinite_color = HOVER if infinite_btn.collidepoint(mouse_pos) else LIGHT_GRAY
        score_color = HOVER if score_btn.collidepoint(mouse_pos) else LIGHT_GRAY

        pygame.draw.rect(WIN, infinite_color, infinite_btn, border_radius=12)
        pygame.draw.rect(WIN, score_color, score_btn, border_radius=12)

        infinite_text = font_small.render("Нескінченний режим", True, BLACK)
        score_text = font_small.render("Режим з рахунком", True, BLACK)

        WIN.blit(infinite_text, (infinite_btn.centerx - infinite_text.get_width() // 2,
                                 infinite_btn.centery - infinite_text.get_height() // 2))
        WIN.blit(score_text, (score_btn.centerx - score_text.get_width() // 2,
                              score_btn.centery - score_text.get_height() // 2))

        # --- Слайдер ---
        slider_text = font_small.render(f"Макс. рахунок (10–75): {slider_value}", True, WHITE)
        slider_text_y = 440
        WIN.blit(slider_text, (WIDTH // 2 - slider_text.get_width() // 2, slider_text_y))

        slider_line_width = 300
        slider_line_x = WIDTH // 2 - slider_line_width // 2
        slider_line_y = 490
        pygame.draw.rect(WIN, WHITE, (slider_line_x, slider_line_y, slider_line_width, 5))

        knob_x = slider_line_x + int((slider_value - 10) / 65 * slider_line_width)
        knob = pygame.Rect(knob_x - 10, slider_line_y - 5, 20, 20)
        knob_color = BLUE if dragging else LIGHT_GRAY
        pygame.draw.rect(WIN, knob_color, knob, border_radius=5)

        pygame.display.flip()

        # --- обработка событий ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if infinite_btn.collidepoint(event.pos):
                    game("infinite")
                if score_btn.collidepoint(event.pos):
                    game("score", target_score=slider_value)
                if knob.collidepoint(event.pos):
                    dragging = True
            if event.type == pygame.MOUSEBUTTONUP:
                dragging = False
            if event.type == pygame.MOUSEMOTION and dragging:
                mouse_x = max(slider_line_x, min(slider_line_x + slider_line_width, event.pos[0]))
                slider_value = 10 + int((mouse_x - slider_line_x) / slider_line_width * 65)


menu()