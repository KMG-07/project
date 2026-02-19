import pygame
import sys
import os
pygame.init()
pygame.mixer.init()

# Screen 
WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2 Player Football Game")

clock = pygame.time.Clock()
font = pygame.font.Font(None, 60)
number_font = pygame.font.Font(None, 35)

# -----------------------
# Load Images
# -----------------------
# base directory for resources (folder where this script lives)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def res(path):
    return os.path.join(BASE_DIR, path)
try:
    background = pygame.image.load(res("background.png"))
    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
except FileNotFoundError:
    print("⚠️ background.png not found, using colored background")
    background = None

try:
    ball_img = pygame.image.load(res("ball.png"))
    ball_img = pygame.transform.scale(ball_img, (20, 20))
    
except FileNotFoundError:
    print("⚠️ ball.png not found, using circle for ball")
    ball_img = None

# Load Sounds

try:
    pygame.mixer.music.load(res("bg_music.mp3"))
    pygame.mixer.music.play(-1)
except:
    pass

try:
    kick_sound = pygame.mixer.Sound(res("kick.wav"))
except:
    kick_sound = None

try:
    goal_sound = pygame.mixer.Sound(res("goal.wav"))
except:
    goal_sound = None

# Game Objects
p1 = pygame.Rect(100, HEIGHT//2, 40, 80)
p2 = pygame.Rect(WIDTH-140, HEIGHT//2, 40, 80)
ball = pygame.Rect(WIDTH//2, HEIGHT//2, 20, 20)

goal_width = 35
goal_height = 260
left_goal = pygame.Rect(0, HEIGHT//2 - goal_height//2, goal_width, goal_height)
right_goal = pygame.Rect(WIDTH - goal_width, HEIGHT//2 - goal_height//2, goal_width, goal_height)

ball_speed = [0, 0]
player_speed = 6
friction = 0.98


# Goal vertical movement speed
left_goal_speed = [2]   # positive = down, negative = up
right_goal_speed = [2]

score1 = 0
score2 = 0

# Reset Ball
def reset_ball():
    ball.center = (WIDTH//2, HEIGHT//2)
    ball_speed[0] = 0
    ball_speed[1] = 0

# Draw Bold Stickman
def draw_stickman(surface, rect, color):
    head_radius = 14
    head_center = (rect.centerx, rect.y + head_radius)
    pygame.draw.circle(surface, color, head_center, head_radius)
    body_start = (rect.centerx, rect.y + 2*head_radius)
    body_end = (rect.centerx, rect.y + 65)
    pygame.draw.line(surface, color, body_start, body_end, 6)
    pygame.draw.line(surface, color, (rect.centerx - 25, rect.y + 40), (rect.centerx + 25, rect.y + 40), 6)
    pygame.draw.line(surface, color, body_end, (rect.centerx - 20, rect.bottom), 6)
    pygame.draw.line(surface, color, body_end, (rect.centerx + 20, rect.bottom), 6)

# Game Loop
running = True
winner = None
while running:
    dt = clock.tick(60) / 16  # normalize movement to ~60 FPS

    # Draw background
    if background:
        screen.blit(background, (0, 0))
    else:
        screen.fill((34, 139, 34))  # Dark green fallback

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if winner is None:  # Only allow movement if no winner
        keys = pygame.key.get_pressed()
        
        # Player controls
        if keys[pygame.K_LEFT]: p1.x -= player_speed * dt
        if keys[pygame.K_RIGHT]: p1.x += player_speed * dt
        if keys[pygame.K_UP]: p1.y -= player_speed * dt
        if keys[pygame.K_DOWN]: p1.y += player_speed * dt

        if keys[pygame.K_a]: p2.x -= player_speed * dt
        if keys[pygame.K_d]: p2.x += player_speed * dt
        if keys[pygame.K_w]: p2.y -= player_speed * dt
        if keys[pygame.K_s]: p2.y += player_speed * dt

        p1.clamp_ip(screen.get_rect())
        p2.clamp_ip(screen.get_rect())

        
        # Move goals up and down (bounce at top/bottom)
        left_goal.y += left_goal_speed[0]
        right_goal.y += right_goal_speed[0]


        # Reverse direction if hitting top/bottom
        if left_goal.top <= 0 or left_goal.bottom >= HEIGHT:
            left_goal_speed[0] *= -1
        if right_goal.top <= 0 or right_goal.bottom >= HEIGHT:
            right_goal_speed[0] *= -1

       
        # Move Ball
        ball.x += ball_speed[0] * dt
        ball.y += ball_speed[1] * dt

        ball_speed[0] *= friction
        ball_speed[1] *= friction

        if ball.left <= 0 or ball.right >= WIDTH:
            ball_speed[0] *= -1
        if ball.top <= 0 or ball.bottom >= HEIGHT:
            ball_speed[1] *= -1

        # Goal Detection BEFORE player collisions
        if ball.colliderect(left_goal):
            score2 += 1
            if goal_sound: goal_sound.play()
            reset_ball()
        elif ball.colliderect(right_goal):
            score1 += 1
            if goal_sound: goal_sound.play()
            reset_ball()

        # Ball collision with players
        if not ball.colliderect(left_goal) and p1.colliderect(ball):
            if kick_sound: kick_sound.play()
            ball_speed[0] = 7
            ball_speed[1] = 2

        if not ball.colliderect(right_goal) and p2.colliderect(ball):
            if kick_sound: kick_sound.play()
            ball_speed[0] = -7
            ball_speed[1] = -2

        ball.clamp_ip(screen.get_rect())

        # Check for winner
        if score1 >= 3:
            winner = "Player 1"
        elif score2 >= 3:
            winner = "Player 2"

   
    # Draw goals
    pygame.draw.rect(screen, (255, 255, 0), left_goal)
    pygame.draw.rect(screen, (255, 255, 0), right_goal)

    
    # Draw stickmen
    draw_stickman(screen, p1, (255,0,0))
    draw_stickman(screen, p2, (0,0,255))
    screen.blit(number_font.render("1", True, (255,255,255)), (p1.x, p1.y - 25))
    screen.blit(number_font.render("2", True, (255,255,255)), (p2.x, p2.y - 25))

    # Draw ball
    if ball_img:
        screen.blit(ball_img, ball)
    else:
        pygame.draw.circle(screen, (255, 255, 255), ball.center, 10)


    # Display score
    score_text = font.render(f"{score1}  -  {score2}", True, (255,255,255))
    screen.blit(score_text, (WIDTH//2 - 80, 20))


    # Display winner 
    if winner is not None:
        win_text = font.render(f"{winner} Wins!", True, (255, 255, 0))
        screen.blit(win_text, (WIDTH//2 - 150, HEIGHT//2 - 50))

    pygame.display.flip()

pygame.quit()
sys.exit()
