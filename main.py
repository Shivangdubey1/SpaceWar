import random
import sys
import pygame

pygame.init()
W, H = 600, 750
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Mini Space Shooter")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 22, bold=True)

stars = [[random.randint(0, W), random.randint(0, H), random.randint(1, 3)] for _ in range(55)]


def reset():
    # Easier: 5 starting HP instead of 3
    return pygame.Rect(W // 2 - 20, H - 80, 40, 40), 5, 0.0, [], [], [], [], 0, 1, 0.0, False


player, hp, invuln, bullets, e_bullets, enemies, particles, score, level, spawn_timer, game_over = reset()
shoot_cd = 0.0
bg_y = 0.0
bg_scroll_speed = 45.0


def load_scaled_image(path, size, alpha=False):
    try:
        img = pygame.image.load(path)
        img = img.convert_alpha() if alpha else img.convert()
        return pygame.transform.smoothscale(img, size)
    except pygame.error as exc:
        print(f"Warning: could not load '{path}' ({exc}). Using fallback.")
        return None


bg_img = load_scaled_image("assets/background.png", (W, H), alpha=False)
plane_img = load_scaled_image("assets/plane.png", (player.w, player.h), alpha=True)


def explode(x, y, count, color):
    for _ in range(count):
        particles.append([x, y, random.uniform(-160, 160), random.uniform(-160, 160), 0.4, color])


while True:
    dt = min(clock.tick(60) / 1000.0, 0.05)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            player, hp, invuln, bullets, e_bullets, enemies, particles, score, level, spawn_timer, game_over = reset()

    keys = pygame.key.get_pressed()
    bg_y = (bg_y + bg_scroll_speed * dt) % H
    for s in stars:
        s[1] = (s[1] + s[2] * 50 * dt) % H

    if not game_over:
        invuln = max(0.0, invuln - dt)
        shoot_cd = max(0.0, shoot_cd - dt)

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x = max(0, player.x - 400 * dt)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x = min(W - player.w, player.x + 400 * dt)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            player.y = max(60, player.y - 340 * dt)
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            player.y = min(H - player.h - 10, player.y + 340 * dt)

        if keys[pygame.K_SPACE] and shoot_cd == 0:
            bullets.append(pygame.Rect(player.centerx - 3, player.top - 12, 6, 14))
            shoot_cd = 0.14  # Slightly faster firing

        spawn_timer -= dt
        if spawn_timer <= 0:
            is_big = random.random() < 0.18  # Fewer big enemies (was 0.25)
            size = (64, 50) if is_big else (32, 32)
            e_hp = (2 + level // 2) if is_big else 1  # Tankier big ships toned down
            speed = (75 if is_big else 130) + level * 10
            rect = pygame.Rect(random.randint(15, W - size[0] - 15), -size[1], *size)
            enemies.append({"rect": rect, "hp": e_hp, "max_hp": e_hp, "big": is_big, "speed": speed, "cd": 1.6})
            spawn_timer = max(0.55, 1.25 - level * 0.06)  # Slower spawn ramp

        for b in bullets[:]:
            b.y -= 720 * dt
            if b.bottom < 0:
                bullets.remove(b)

        for eb in e_bullets[:]:
            eb.y += (250 + level * 14) * dt  # Slower enemy shots
            if eb.top > H:
                e_bullets.remove(eb)
            elif eb.colliderect(player) and invuln == 0:
                hp -= 1
                invuln = 1.4  # Longer recovery window after a hit
                explode(player.centerx, player.centery, 12, (255, 160, 50))
                e_bullets.remove(eb)
                if hp <= 0:
                    game_over = True

        for e in enemies[:]:
            e["rect"].y += e["speed"] * dt
            if e["big"]:
                e["cd"] -= dt
                if e["cd"] <= 0 and e["rect"].top > 10:
                    e_bullets.append(pygame.Rect(e["rect"].centerx - 3, e["rect"].bottom, 6, 12))
                    e["cd"] = max(1.2, 2.3 - level * 0.08)

            if e["rect"].top > H:
                enemies.remove(e)
            elif e["rect"].colliderect(player) and invuln == 0:
                hp -= 1
                invuln = 1.4
                explode(player.centerx, player.centery, 12, (255, 160, 50))
                if not e["big"]:
                    enemies.remove(e)
                if hp <= 0:
                    game_over = True

        for b in bullets[:]:
            for e in enemies[:]:
                if b.colliderect(e["rect"]):
                    e["hp"] -= 1
                    if b in bullets:
                        bullets.remove(b)
                    explode(b.centerx, b.top, 4, (255, 230, 80))
                    if e["hp"] <= 0:
                        explode(e["rect"].centerx, e["rect"].centery, 18 if e["big"] else 8, (255, 120, 60))
                        score += 3 if e["big"] else 1
                        level = 1 + score // 20  # Slower level-up pacing (was 15)
                        enemies.remove(e)
                    break

        for pt in particles[:]:
            pt[0] += pt[2] * dt
            pt[1] += pt[3] * dt
            pt[4] -= dt
            if pt[4] <= 0:
                particles.remove(pt)

    # Scrolling background with fallback
    if bg_img is not None:
        draw_y = int(bg_y)
        screen.blit(bg_img, (0, draw_y - H))
        screen.blit(bg_img, (0, draw_y))
    else:
        screen.fill((8, 10, 24))

    for x, y, r in stars:
        pygame.draw.circle(screen, (180, 190, 220), (int(x), int(y)), r)

    for pt in particles:
        pygame.draw.circle(screen, pt[5], (int(pt[0]), int(pt[1])), max(1, int(pt[4] * 12)))

    if not game_over and (invuln == 0 or int(invuln * 14) % 2 == 0):
        if plane_img is not None:
            screen.blit(plane_img, player.topleft)
        else:
            pts = [
                (player.centerx, player.top),
                (player.right, player.bottom),
                (player.centerx, player.bottom - 8),
                (player.left, player.bottom),
            ]
            pygame.draw.polygon(screen, (60, 200, 255), pts)
        pygame.draw.circle(screen, (255, 180, 50), (player.centerx, player.bottom + 3), random.randint(3, 6))

    for b in bullets:
        pygame.draw.rect(screen, (255, 230, 80), b, border_radius=3)
    for eb in e_bullets:
        pygame.draw.rect(screen, (255, 70, 90), eb, border_radius=3)

    for e in enemies:
        r = e["rect"]
        if e["big"]:
            pygame.draw.rect(screen, (175, 65, 255), r, border_radius=8)
            pygame.draw.rect(screen, (60, 60, 80), (r.x, r.y - 10, r.w, 5))
            pygame.draw.rect(screen, (255, 70, 90), (r.x, r.y - 10, int(r.w * (e["hp"] / e["max_hp"])), 5))
        else:
            pts = [(r.centerx, r.bottom), (r.left, r.top), (r.right, r.top)]
            pygame.draw.polygon(screen, (255, 70, 90), pts)

    screen.blit(font.render(f"Score: {score}   Level: {level}   HP: {hp}", True, (240, 245, 255)), (15, 15))
    if game_over:
        screen.blit(font.render("GAME OVER - Press R to Restart", True, (255, 80, 80)), (110, H // 2))

    pygame.display.flip()