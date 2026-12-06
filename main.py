import random
import sys
import pygame

pygame.init()
W, H = 600, 750
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Mini Space Shooter")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 24, bold=True)

stars = [[random.randint(0, W), random.randint(0, H), random.randint(1, 3)] for _ in range(50)]


def reset():
    return pygame.Rect(W // 2 - 20, H - 70, 40, 40), [], [], 0, 1, 0, False


player, bullets, enemies, score, level, spawn_timer, game_over = reset()
shoot_cd = 0

while True:
    dt = clock.tick(60) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            player, bullets, enemies, score, level, spawn_timer, game_over = reset()

    keys = pygame.key.get_pressed()
    for s in stars:
        s[1] = (s[1] + s[2] * 50 * dt) % H

    if not game_over:
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x = max(0, player.x - 360 * dt)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x = min(W - player.w, player.x + 360 * dt)

        shoot_cd = max(0, shoot_cd - dt)
        if keys[pygame.K_SPACE] and shoot_cd == 0:
            bullets.append(pygame.Rect(player.centerx - 3, player.top - 12, 6, 14))
            shoot_cd = 0.2

        spawn_timer -= dt
        if spawn_timer <= 0:
            is_big = random.random() < 0.25
            size = (64, 50) if is_big else (32, 32)
            hp = 4 + level if is_big else 1
            speed = (80 if is_big else 160) + level * 15
            rect = pygame.Rect(random.randint(10, W - size[0] - 10), -size[1], *size)
            enemies.append({"rect": rect, "hp": hp, "big": is_big, "speed": speed})
            spawn_timer = max(0.35, 1.1 - level * 0.08)

        for b in bullets[:]:
            b.y -= 650 * dt
            if b.bottom < 0:
                bullets.remove(b)

        for e in enemies[:]:
            e["rect"].y += e["speed"] * dt
            if e["rect"].top > H:
                enemies.remove(e)
            elif e["rect"].colliderect(player):
                game_over = True

        for b in bullets[:]:
            for e in enemies[:]:
                if b.colliderect(e["rect"]):
                    e["hp"] -= 1
                    if b in bullets:
                        bullets.remove(b)
                    if e["hp"] <= 0:
                        score += 3 if e["big"] else 1
                        level = 1 + score // 15
                        enemies.remove(e)
                    break

    screen.fill((8, 10, 24))
    for x, y, r in stars:
        pygame.draw.circle(screen, (180, 190, 220), (int(x), int(y)), r)

    if not game_over:
        pts = [(player.centerx, player.top), (player.right, player.bottom), (player.left, player.bottom)]
        pygame.draw.polygon(screen, (60, 200, 255), pts)

    for b in bullets:
        pygame.draw.rect(screen, (255, 230, 80), b)
    for e in enemies:
        color = (190, 70, 255) if e["big"] else (255, 70, 90)
        pygame.draw.rect(screen, color, e["rect"], border_radius=6)

    screen.blit(font.render(f"Score: {score}  Level: {level}", True, (240, 245, 255)), (15, 15))
    if game_over:
        screen.blit(font.render("GAME OVER - Press R to Restart", True, (255, 80, 80)), (95, H // 2))

    pygame.display.flip()