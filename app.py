import cv2
import mediapipe as mp
import pygame
import sys
import time

# ---------------- Hand Tracker ----------------
class HandTracker:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5)

    def get_hand_x(self, frame):
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        if results.multi_hand_landmarks:
            lm = results.multi_hand_landmarks[0].landmark[8]
            return lm.x
        return None


# ---------------- Pygame Setup ----------------
pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("T A M Brick Breaker")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLUE  = (0, 120, 255)
BLACK = (0, 0, 0)

PADDLE_W, PADDLE_H = 150, 20
paddle_y = HEIGHT - 60
BALL_RADIUS = 10

font_big = pygame.font.SysFont("Arial", 72, bold=True)
font_small = pygame.font.SysFont("Arial", 36, bold=True)

cap = cv2.VideoCapture(0)
hand_tracker = HandTracker()


def create_tam_bricks():
    """Create T A M letter pattern of bricks."""
    bricks = []
    brick_w = WIDTH // 38
    brick_h = HEIGHT // 28
    gap = 4
    start_x = WIDTH // 12
    start_y = HEIGHT // 10

    def add(px, py):
        bricks.append(pygame.Rect(px, py, brick_w - 2, brick_h - 2))

    # --- T ---
    for c in range(9):
        add(start_x + c*(brick_w+gap), start_y)
    for r in range(1, 12):
        add(start_x + 4*(brick_w+gap), start_y + r*(brick_h+gap))

    # --- A ---
    ax = start_x + 12*(brick_w+gap)
    for r in range(12):
        add(ax, start_y + r*(brick_h+gap))
        add(ax + 6*(brick_w+gap), start_y + r*(brick_h+gap))
    for c in range(1, 6):
        add(ax + c*(brick_w+gap), start_y)
    for c in range(1, 6):
        add(ax + c*(brick_w+gap), start_y + 6*(brick_h+gap))

    # --- M ---
    mx = ax + 12*(brick_w+gap)
    for r in range(12):
        add(mx, start_y + r*(brick_h+gap))
        add(mx + 6*(brick_w+gap), start_y + r*(brick_h+gap))
    for d in range(1, 6):
        add(mx + d*(brick_w+gap), start_y + d*(brick_h+gap))
        add(mx + (6 - d)*(brick_w+gap), start_y + d*(brick_h+gap))
    return bricks


def game_loop():
    START_SPEED = 8
    lives = 3
    bricks = create_tam_bricks()

    def reset_ball():
        return WIDTH // 2, HEIGHT // 2, START_SPEED, -START_SPEED, time.time()

    ball_x, ball_y, ball_speed_x, ball_speed_y, life_start = reset_ball()
    paddle_x = WIDTH // 2 - PADDLE_W // 2

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    return False  # quit anytime

        # Hand tracking
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        x_norm = hand_tracker.get_hand_x(frame)
        if x_norm is not None:
            paddle_x = int(x_norm * WIDTH - PADDLE_W / 2)
        paddle_x = max(0, min(WIDTH - PADDLE_W, paddle_x))

        # Gentle speed increase over time for this life
        elapsed = time.time() - life_start
        speed_boost = 1 + (elapsed / 20.0) * 0.1   # +0.1 every 20 sec

        old_y = ball_y
        ball_x += ball_speed_x * speed_boost
        ball_y += ball_speed_y * speed_boost

        # Wall collisions
        if ball_x - BALL_RADIUS <= 0 or ball_x + BALL_RADIUS >= WIDTH:
            ball_speed_x *= -1
        if ball_y - BALL_RADIUS <= 0:
            ball_speed_y *= -1

        # Paddle collision (sweep detection)
        paddle_rect = pygame.Rect(paddle_x, paddle_y, PADDLE_W, PADDLE_H)
        if old_y + BALL_RADIUS <= paddle_y and ball_y + BALL_RADIUS >= paddle_y:
            if paddle_rect.left - BALL_RADIUS <= ball_x <= paddle_rect.right + BALL_RADIUS:
                ball_y = paddle_y - BALL_RADIUS
                ball_speed_y = -abs(ball_speed_y)

        # Missed paddle
        if ball_y - BALL_RADIUS > HEIGHT:
            lives -= 1
            if lives == 0:
                return show_game_over()
            ball_x, ball_y, ball_speed_x, ball_speed_y, life_start = reset_ball()

        # Brick collisions
        new_bricks = []
        for b in bricks:
            if b.collidepoint(ball_x, ball_y):
                ball_speed_y *= -1
            else:
                new_bricks.append(b)
        bricks = new_bricks

        # Draw
        screen.fill(BLACK)
        for b in bricks:
            pygame.draw.rect(screen, BLUE, b, border_radius=14)
        pygame.draw.rect(screen, WHITE, paddle_rect, border_radius=12)
        pygame.draw.circle(screen, WHITE, (int(ball_x), int(ball_y)), BALL_RADIUS)
        for i in range(lives):
            pygame.draw.circle(screen, WHITE, (40 + i * 30, 30), 10)

        pygame.display.flip()
        clock.tick(60)
    return False


def show_game_over():
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    return False
                if event.key == pygame.K_r:
                    return True
        screen.fill(BLACK)
        t1 = font_big.render("GAME OVER", True, BLUE)
        t2 = font_small.render("Press R to Restart or Q to Quit", True, WHITE)
        screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, HEIGHT // 2 - 100))
        screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, HEIGHT // 2))
        pygame.display.flip()
        clock.tick(30)


# ---------------- Main Loop ----------------
while True:
    restart = game_loop()
    if not restart:
        break

cap.release()
cv2.destroyAllWindows()
pygame.quit()
sys.exit()
