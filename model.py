import random

import pygame

from settings import CYAN, HEIGHT, PINK, WIDTH


class Bullet:
    def __init__(self, x, y, speed, color):
        self.rect = pygame.Rect(x - 3, y - 10, 6, 14)
        self.speed = speed
        self.color = color

    def update(self, dt):
        self.rect.y += round(self.speed * dt)


class Player:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH // 2 - 24, HEIGHT - 78, 48, 34)
        self.speed = 430
        self.shot_cooldown = 0

    def update(self, dt, direction):
        self.shot_cooldown = max(0, self.shot_cooldown - dt)
        self.rect.x += round(direction * self.speed * dt)
        self.rect.clamp_ip(pygame.Rect(16, 0, WIDTH - 32, HEIGHT))

    def shoot(self):
        self.shot_cooldown = 0.28
        return Bullet(self.rect.centerx, self.rect.top, -570, CYAN)


class Invader:
    def __init__(self, x, y, row, column):
        self.rect = pygame.Rect(x, y, 32, 32)
        self.row = row
        self.column = column
        self.alive = True


def create_invaders():
    return [
        Invader(105 + column * 62, 105 + row * 48, row, column)
        for row in range(5)
        for column in range(11)
    ]


def create_barriers():
    pattern = (
        "..#####..",
        ".#######.",
        "#########",
        "#########",
        "###...###",
        "##.....##",
    )
    blocks = []
    block_size = 9
    for center_x in (190, 450, 710):
        left = center_x - len(pattern[0]) * block_size // 2
        for row, line in enumerate(pattern):
            for column, pixel in enumerate(line):
                if pixel == "#":
                    blocks.append(
                        pygame.Rect(
                            left + column * block_size,
                            525 + row * block_size,
                            block_size - 1,
                            block_size - 1,
                        )
                    )
    return blocks


class GameModel:
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"

    def __init__(self):
        self.state = self.MENU
        self.wave = 1
        self.score = 0
        self.lives = 3
        self._reset_round()

    def _reset_round(self):
        self.player = Player()
        self.invaders = create_invaders()
        self.player_bullets = []
        self.enemy_bullets = []
        self.barrier_blocks = create_barriers()
        self.invader_direction = 1
        self.invader_step_timer = 0
        self.enemy_shot_timer = 1.0
        self.animation_timer = 0
        self.animation_frame = 0

    def start(self):
        self.score = 0
        self.lives = 3
        self.wave = 1
        self._reset_round()
        self.state = self.PLAYING

    def toggle_pause(self):
        if self.state == self.PLAYING:
            self.state = self.PAUSED
        elif self.state == self.PAUSED:
            self.state = self.PLAYING

    def _move_invaders(self, dt):
        self.invader_step_timer += dt
        step_delay = max(0.10, 0.52 - (self.wave - 1) * 0.045)
        if self.invader_step_timer < step_delay:
            return

        self.invader_step_timer -= step_delay
        alive = [invader for invader in self.invaders if invader.alive]
        if not alive:
            return

        next_left = min(invader.rect.left for invader in alive) + self.invader_direction * 14
        next_right = max(invader.rect.right for invader in alive) + self.invader_direction * 14
        if next_left < 24 or next_right > WIDTH - 24:
            self.invader_direction *= -1
            for invader in alive:
                invader.rect.y += 22
        else:
            for invader in alive:
                invader.rect.x += self.invader_direction * 14

        if any(invader.rect.bottom >= self.player.rect.top for invader in alive):
            self.state = self.GAME_OVER

    def _fire_enemy_bullet(self):
        lowest_by_column = {}
        for invader in self.invaders:
            if invader.alive:
                current = lowest_by_column.get(invader.column)
                if current is None or invader.row > current.row:
                    lowest_by_column[invader.column] = invader

        if lowest_by_column:
            shooter = random.choice(list(lowest_by_column.values()))
            self.enemy_bullets.append(
                Bullet(shooter.rect.centerx, shooter.rect.bottom, 310 + self.wave * 12, PINK)
            )

        self.enemy_shot_timer = random.uniform(
            max(0.35, 1.25 - self.wave * 0.06),
            max(0.55, 1.8 - self.wave * 0.07),
        )

    def _remove_bullet_on_barrier(self, bullet):
        for block in self.barrier_blocks:
            if bullet.rect.colliderect(block):
                self.barrier_blocks.remove(block)
                return True
        return False

    def update(self, dt, move_direction=0, shooting=False):
        if self.state != self.PLAYING:
            return

        self.player.update(dt, move_direction)
        if shooting and self.player.shot_cooldown <= 0:
            self.player_bullets.append(self.player.shoot())

        self._move_invaders(dt)
        self.enemy_shot_timer -= dt
        if self.enemy_shot_timer <= 0:
            self._fire_enemy_bullet()

        self.animation_timer += dt
        if self.animation_timer >= 0.35:
            self.animation_timer = 0
            self.animation_frame = 1 - self.animation_frame

        for bullet in self.player_bullets[:]:
            bullet.update(dt)
            hit = False
            for invader in self.invaders:
                if invader.alive and bullet.rect.colliderect(invader.rect):
                    invader.alive = False
                    self.score += (5 - invader.row) * 10
                    hit = True
                    break
            if not hit:
                hit = self._remove_bullet_on_barrier(bullet)
            if hit or bullet.rect.bottom < 0:
                self.player_bullets.remove(bullet)

        for bullet in self.enemy_bullets[:]:
            bullet.update(dt)
            hit = self._remove_bullet_on_barrier(bullet)
            if not hit and bullet.rect.colliderect(self.player.rect):
                self.lives -= 1
                hit = True
                if self.lives <= 0:
                    self.state = self.GAME_OVER
            if hit or bullet.rect.top > HEIGHT:
                self.enemy_bullets.remove(bullet)

        if self.state != self.PLAYING:
            return

        if not any(invader.alive for invader in self.invaders):
            self.wave += 1
            self.invaders = create_invaders()
            self.barrier_blocks = create_barriers()
            self.enemy_shot_timer = 0.8
            self.invader_step_timer = 0
