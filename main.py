import pygame
import sys
import random

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird Clone")

# Load and scale background image
background = pygame.image.load("background.jpg")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

# Load and scale UFO image (stretched wider)
bird_radius = 20
UFO_WIDTH = int(bird_radius * 2 * 1.5)  # 1.5x wider
UFO_HEIGHT = bird_radius * 2
ufo_img = pygame.image.load("ufo.png").convert_alpha()
ufo_img = pygame.transform.scale(ufo_img, (UFO_WIDTH, UFO_HEIGHT))

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 128, 0)
LIGHT_YELLOW = (200, 200, 0)
GRAY = (180, 180, 180)
DARK_GRAY = (100, 100, 100)

# Bird properties
bird_x = 60
bird_y = HEIGHT // 2
bird_vel = 0
gravity = 0.7
flap_power = -10

# Pipe properties
pipe_width = 60
pipe_gap = 160
pipe_speed = 4
pipes = []

# Score
score = 0
high_score = 0
font = pygame.font.SysFont(None, 48)
small_font = pygame.font.SysFont(None, 36)

clock = pygame.time.Clock()

def draw_bird(x, y):
    # Center the stretched UFO image
    screen.blit(ufo_img, (int(x - UFO_WIDTH // 2), int(y - UFO_HEIGHT // 2)))

def draw_pipe(x, top_height):
    pygame.draw.rect(screen, GREEN, (x, 0, pipe_width, top_height))
    pygame.draw.rect(screen, GREEN, (x, top_height + pipe_gap, pipe_width, HEIGHT - (top_height + pipe_gap)))

def show_score(score):
    text = font.render(str(score), True, BLACK)
    screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 30))

def draw_button(rect, text, active):
    color = DARK_GRAY if active else GRAY
    pygame.draw.rect(screen, color, rect)
    pygame.draw.rect(screen, BLACK, rect, 2)
    label = small_font.render(text, True, BLACK)
    screen.blit(label, (rect.x + (rect.width - label.get_width()) // 2, rect.y + (rect.height - label.get_height()) // 2))

def wait_for_menu(play_rect, auto_rect, quit_rect):
    while True:
        screen.blit(background, (0, 0))
        title = font.render("Flappy Bird", True, BLACK)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))
        draw_button(play_rect, "Play", play_rect.collidepoint(pygame.mouse.get_pos()))
        draw_button(auto_rect, "Auto Play", auto_rect.collidepoint(pygame.mouse.get_pos()))
        draw_button(quit_rect, "Quit", quit_rect.collidepoint(pygame.mouse.get_pos()))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_rect.collidepoint(event.pos):
                    return "play"
                if auto_rect.collidepoint(event.pos):
                    return "auto"
                if quit_rect.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

def wait_for_gameover(score, prev_high_score, replay_rect, quit_rect):
    is_new_high = score > prev_high_score
    while True:
        screen.blit(background, (0, 0))
        over = font.render("Game Over", True, BLACK)
        score_text = small_font.render(f"Score: {score}", True, BLACK)
        screen.blit(over, (WIDTH // 2 - over.get_width() // 2, 120))
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 200))
        if is_new_high:
            high_text = small_font.render(f"New High Score!", True, (255, 0, 0))
            prev_text = small_font.render(f"Previous High Score: {prev_high_score}", True, BLACK)
            screen.blit(high_text, (WIDTH // 2 - high_text.get_width() // 2, 250))
            screen.blit(prev_text, (WIDTH // 2 - prev_text.get_width() // 2, 280))
        else:
            high_text = small_font.render(f"High Score: {prev_high_score}", True, BLACK)
            screen.blit(high_text, (WIDTH // 2 - high_text.get_width() // 2, 250))
        draw_button(replay_rect, "Replay", replay_rect.collidepoint(pygame.mouse.get_pos()))
        draw_button(quit_rect, "Quit", quit_rect.collidepoint(pygame.mouse.get_pos()))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if replay_rect.collidepoint(event.pos):
                    return "replay"
                if quit_rect.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

def main_game(auto_play=False):
    global bird_y, bird_vel, score
    pipes.clear()
    bird_y = HEIGHT // 2
    bird_vel = 0
    score = 0
    frame_count = 0
    running = True
    pipes.append([WIDTH, random.randint(100, HEIGHT - pipe_gap - 100), False])
    while running:
        screen.blit(background, (0, 0))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if not auto_play and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    bird_vel = flap_power

        # --- Improved Sensor-like Auto Play Logic ---
        if auto_play and pipes:
            next_pipe = None
            for pipe in pipes:
                if pipe[0] + pipe_width > bird_x:
                    next_pipe = pipe
                    break
            if next_pipe:
                # Target: slightly below the center of the gap in the next pipe
                target_y = next_pipe[1] + pipe_gap * 0.55
                margin = 5  # Allow a small margin for smoother flying
                # Flap if the bird is below the target and falling
                if bird_y > target_y + margin and bird_vel > 0:
                    bird_vel = flap_power
                # If the bird is above the target, do nothing (gravity will pull it down)

        # Bird physics
        bird_vel += gravity
        bird_y += bird_vel

        # Add new pipes with scored flag
        frame_count += 1
        if frame_count % 90 == 0:
            pipes.append([WIDTH, random.randint(100, HEIGHT - pipe_gap - 100), False])

        # Move pipes
        for pipe in pipes:
            pipe[0] -= pipe_speed

        # Remove off-screen pipes
        pipes[:] = [pipe for pipe in pipes if pipe[0] + pipe_width > 0]

        # Draw bird (UFO) and pipes
        draw_bird(bird_x, bird_y)
        for pipe in pipes:
            draw_pipe(pipe[0], pipe[1])

        # Collision detection
        bird_rect = pygame.Rect(bird_x - UFO_WIDTH // 2, bird_y - UFO_HEIGHT // 2, UFO_WIDTH, UFO_HEIGHT)
        for pipe in pipes:
            top_rect = pygame.Rect(pipe[0], 0, pipe_width, pipe[1])
            bottom_rect = pygame.Rect(pipe[0], pipe[1] + pipe_gap, pipe_width, HEIGHT - (pipe[1] + pipe_gap))
            if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect):
                running = False

        # Ground and ceiling collision
        if bird_y - UFO_HEIGHT // 2 < 0 or bird_y + UFO_HEIGHT // 2 > HEIGHT:
            running = False

        # Score update (only once per pipe)
        for pipe in pipes:
            if not pipe[2] and pipe[0] + pipe_width < bird_x:
                score += 1
                pipe[2] = True

        show_score(score)
        pygame.display.flip()
        clock.tick(60)
    return score

def main():
    global high_score
    play_rect = pygame.Rect(WIDTH // 2 - 80, 200, 160, 60)
    auto_rect = pygame.Rect(WIDTH // 2 - 80, 270, 160, 60)
    quit_rect = pygame.Rect(WIDTH // 2 - 80, 340, 160, 60)
    replay_rect = pygame.Rect(WIDTH // 2 - 80, 300, 160, 60)
    quit_rect2 = pygame.Rect(WIDTH // 2 - 80, 380, 160, 60)

    # Show menu once at the start
    action = wait_for_menu(play_rect, auto_rect, quit_rect)
    if action in ("play", "auto"):
        auto_play = (action == "auto")
        while True:
            score = main_game(auto_play=auto_play)
            prev_high = high_score
            if score > high_score:
                high_score = score
            action2 = wait_for_gameover(score, prev_high, replay_rect, quit_rect2)
            if action2 == "replay":
                continue  # Restart game directly
            else:
                break  # Quit

if __name__ == "__main__":
    main()