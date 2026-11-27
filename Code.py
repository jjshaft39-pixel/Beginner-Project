import math
import random
import pygame

pygame.init()
screen = pygame.display.set_mode((800, 500))
pygame.display.set_caption("Basketball Free Throw")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 25)

ball = [120, 400]
shots = 0
score = 0
flying = False
velocity = [0, 0]
scored_this_shot = False
running = True

while running:
    dt = clock.tick(60) / 1000
    mouse_pos = pygame.mouse.get_pos()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        if e.type == pygame.MOUSEBUTTONDOWN and not flying:
            mx, my = e.pos

            dx, dy = 120 - mx, 400 - my

            power = max(
                math.hypot(dx, dy), 50
            )                       
            angle_dx = dx / power
            angle_dy = dy / power


            velocity = [angle_dx * power * 6.5, angle_dy * power * 6.5]
            flying = True
            shots += 1
            scored_this_shot = False

    if flying:
        ball[0] += velocity[0] * dt
        ball[1] += velocity[1] * dt
        velocity[1] += 400 * dt # Gravity


        if (
            not scored_this_shot
            and velocity[1] > 0
            and 580 < ball[0] < 655
            and 170 <= ball[1] <= 190
        ):
            score += 1
            scored_this_shot = True


        if ball[1] > 500 or ball[0] > 850 or ball[0] < 0 or ball[1] < -100:
            ball = [120, 400]
            flying = False


    screen.fill((35, 70, 110))
    pygame.draw.rect(screen, (190, 130, 80), (0, 450, 800, 50))
    pygame.draw.line(screen, "white", (610, 130), (610, 235), 5)
    pygame.draw.line(screen, "white", (610, 170), (690, 170), 5)
    pygame.draw.ellipse(screen, (220, 100, 40), (580, 170, 75, 22), 4)


    if not flying:
        pygame.draw.line(
            screen,
            (255, 255, 100),
            (ball[0], ball[1]),
            (
                ball[0] + (120 - mouse_pos[0]) * 0.5,
                ball[1] + (400 - mouse_pos[1]) * 0.5,
            ),
            2
        )

    pygame.draw.circle(
        screen, (240, 120, 30), (int(ball[0]), int(ball[1])), 16
    )
    pygame.draw.line(screen, "white", (600, 170), (600, 130), 4)

    screen.blit(
        font.render(f"Score: {score}/{shots}", True, "white"), (20, 20)
    )
    screen.blit(
        font.render(
            "Click $ pull back away from hoop to shoot", True, "white"
        ),
        (20, 55),
    )
    pygame.display.flip()

pygame.quit()