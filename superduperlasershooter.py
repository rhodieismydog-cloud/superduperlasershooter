"""Mini Shooter - STARTER (Week 10, Lab 18).

The window (MiniShooter) is finished. Your job today is the two classes
above it: Player and Enemy. Each TODO says what to write. When a TODO is
done, find the matching  # >>> UNCOMMENT AFTER TODO n  lines in the window
and remove the # so the window starts using your code.

Run it right now: you should see one ship sitting still. That's correct.
"""
import math
import os
import random          # your Enemy class (TODO 5) will use this
import arcade

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800
SCREEN_TITLE = "Super Duper Laser Shooter!"
HIGH_SCORE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mini_shooter_high_score.txt")

PLAYER_IMAGE = ":resources:images/space_shooter/playerShip1_orange.png"
ENEMY_IMAGE = ":resources:images/space_shooter/playerShip2_orange.png"

ENEMY_SPAWN_SECONDS = 1.5


class Player(arcade.Sprite):
    """The ship the player controls."""

    def __init__(self):
        # arcade.Sprite needs the image path and a scale value.
        super().__init__(PLAYER_IMAGE, scale=0.5)
        self.center_x = SCREEN_WIDTH / 2  # start in the middle of the screen
        self.center_y = 60                # start near the bottom
        self.speed = 5                    # pixels per frame while moving
        self.max_health = 100
        self.health = self.max_health

    def update(self, delta_time=1 / 60):
        # Always call the parent update first so change_x/change_y are applied.
        super().update()

        # Keep the ship on screen if it tries to move past either edge.
        if self.left < 0:
            self.left = 0
        if self.right > SCREEN_WIDTH:
            self.right = SCREEN_WIDTH

    def take_damage(self, amount):
        # Reduce health whenever the player gets hit by an enemy.
        self.health = max(0, self.health - amount)

    def add_extra_hp(self):
        self.health = min(self.max_health, self.health + 20)

    def on_boss_defeat(self):
        self.max_health += 50
        self.health = self.max_health

    def draw_health(self):
        bar_x = 20
        bar_y = SCREEN_HEIGHT - 40
        bar_width = 180
        bar_height = 18
        health_ratio = max(0, min(1, self.health / self.max_health))

        arcade.draw_lrbt_rectangle_filled(bar_x, bar_x + bar_width, bar_y, bar_y + bar_height, arcade.color.DARK_RED)
        arcade.draw_lrbt_rectangle_filled(bar_x, bar_x + bar_width * health_ratio, bar_y, bar_y + bar_height, arcade.color.GREEN)
        arcade.draw_lrbt_rectangle_outline(bar_x, bar_x + bar_width, bar_y, bar_y + bar_height, arcade.color.WHITE, border_width=2)
        arcade.draw_text(f"HP: {self.health}", bar_x + 5, bar_y + 2, arcade.color.WHITE, 12)



        # TODO 1: give the player a speed (try 5) and a health (try 3)

    # TODO 2: write update(self, delta_time=1 / 60)
    #         first line: super().update()   <- this does the moving
    #         then: if the ship's left edge goes below 0, put it back at 0
    #               (same idea for the right edge and SCREEN_WIDTH)

    # TODO 3: write take_damage(self, amount) - lower health by amount

    # TODO 4: write draw_health(self) - draw f"HP: {self.health}" near the
    #         top-left corner with arcade.draw_text


class Enemy(arcade.Sprite):
    def __init__(self, target):
        # Each enemy uses the enemy image and gets a random size/speed.
        super().__init__(ENEMY_IMAGE, scale=0.4)
        self.target = target  # the player ship that the enemy tracks
        self.speed = random.uniform(2.0, 5.0)  # random downward speed for variety
        self.center_x = random.randint(0, SCREEN_WIDTH)  # spawn anywhere across the top
        self.center_y = SCREEN_HEIGHT + 50  # start just above the visible screen
        self.angle = 180  # point the sprite downward (nose facing down)

    def update(self, delta_time=1 / 60):
        # Move down toward the player at a steady speed.
        self.center_y -= self.speed

        # Drift left or right a little to hunt the player.
        if self.target is not None:
            dx = self.target.center_x - self.center_x
            self.center_x += dx * 0.02

        # Let Arcade update the sprite position after we change values.
        super().update()

        # Remove enemy once it leaves the screen.
        if self.top < 0:
            self.remove_from_sprite_lists()


class BombStrikeEnemy(arcade.Sprite):
    def __init__(self, target):
        super().__init__(":resources:images/space_shooter/playerShip1_blue.png", scale=0.5)
        self.target = target
        self.center_x = random.randint(80, SCREEN_WIDTH - 80)
        self.center_y = SCREEN_HEIGHT - 20
        self.hover_time = 0.0
        self.hover_duration = random.uniform(3.0, 5.0)
        self.state = "move_center"
        self.strike_x = self.center_x
        self.strike_y = self.center_y
        self.angle = 90
        self.health = 3
        self.fire_pause_timer = 0.0
        self.fire_pause_duration = 1.0

    def choose_strike_target(self):
        self.strike_x = SCREEN_WIDTH / 2
        self.strike_y = SCREEN_HEIGHT / 2

    def update(self, delta_time=1/60):
        if self.state == "move_center":
            self.center_x += (SCREEN_WIDTH / 2 - self.center_x) * 0.05
            self.center_y += (SCREEN_HEIGHT / 2 - self.center_y) * 0.05
            if abs(self.center_x - SCREEN_WIDTH / 2) < 2 and abs(self.center_y - SCREEN_HEIGHT / 2) < 2:
                self.state = "fire_wait"
                self.fire_pause_timer = 0.0
                self.choose_strike_target()
                self.angle = 180

        elif self.state == "fire_wait":
            self.fire_pause_timer += delta_time
            self.center_x += (SCREEN_WIDTH / 2 - self.center_x) * 0.05
            self.center_y += (SCREEN_HEIGHT / 2 - self.center_y) * 0.05
            if self.fire_pause_timer >= self.fire_pause_duration:
                self.state = "drop_bomb"
                bomb = BombStrike(self.center_x, self.center_y - 10)
                bomb.parent = self.parent
                bomb.change_x = (self.strike_x - self.center_x) * 0.03
                bomb.change_y = -1.5
                self.parent.bomb_list.append(bomb)
                self.change_x = 2.5
                self.change_y = -1.0

        elif self.state == "drop_bomb":
            self.center_x += self.change_x
            self.center_y += self.change_y
            if self.center_y < -40 or self.center_x < -60 or self.center_x > SCREEN_WIDTH + 60:
                self.remove_from_sprite_lists()

        self.angle = 180

        super().update()


class BombStrike(arcade.SpriteCircle):
    def __init__(self, x, y):
        super().__init__(8, arcade.color.RED)
        self.center_x = x
        self.center_y = y
        self.change_x = 0
        self.change_y = -2.0
        self.exploded = False
        self.explosion_spawned = False
        self.damage_radius = 160

    def update(self, delta_time=1/60):
        if not self.exploded:
            self.center_x += self.change_x
            self.center_y += self.change_y
            if self.center_y <= 30:
                self.exploded = True
                self.change_y = 0
                self.center_y = 30

        if self.exploded:
            if not self.explosion_spawned and self.parent is not None:
                for _ in range(9):
                    self.parent.spawn_explosion(self.center_x, self.center_y)
                self.explosion_spawned = True

            if self.parent is not None and self.parent.player is not None:
                dx = self.parent.player.center_x - self.center_x
                dy = self.parent.player.center_y - self.center_y
                distance = math.hypot(dx, dy)
                if distance <= self.damage_radius:
                    self.parent.player.take_damage(20)
            self.remove_from_sprite_lists()


class Meteor(arcade.Sprite):
    def __init__(self):
        super().__init__(":resources:images/space_shooter/meteorGrey_med1.png", scale=0.9)
        self.center_x = random.randint(30, SCREEN_WIDTH - 30)
        self.center_y = SCREEN_HEIGHT + 80
        self.change_y = -2.0
        self.angle = random.randint(0, 360)
        self.health = 10

    def update(self, delta_time=1/60):
        self.angle += 1.5
        super().update()
        if self.bottom < -50:
            self.remove_from_sprite_lists()


class Bullet(arcade.Sprite):
    def __init__(self, x, y, color=arcade.color.BLUE, speed=8, drift_x=0, image_path=":resources:images/space_shooter/laserBlue01.png"):
        super().__init__(image_path, scale=1.0)
        self.center_x = x
        self.center_y = y
        self.change_y = speed
        self.change_x = drift_x
        self.angle = 90
        self.color = color

    def update(self, delta_time=1/60):
        super().update()
        if self.top > SCREEN_HEIGHT + 20 or self.bottom < -30 or self.left < -30 or self.right > SCREEN_WIDTH + 30:
            self.remove_from_sprite_lists()


class RedLaserBeam(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__(":resources:images/space_shooter/laserRed01.png", scale=1.0)
        self.center_x = x
        self.center_y = y + 40
        self.change_y = 8
        self.change_x = 0
        self.angle = 0
        self.lifetime = 0.0

    def update(self, delta_time=1/60):
        super().update()
        self.lifetime += delta_time
        if self.top > SCREEN_HEIGHT + 20 or self.bottom < -30:
            self.remove_from_sprite_lists()


class Heart(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__(arcade.SpriteCircle(12, arcade.color.RED))
        self.center_x = x
        self.center_y = y
        self.change_y = -1.5

    def update(self, delta_time=1/60):
        super().update()
        if self.bottom < -20:
            self.remove_from_sprite_lists()


class HoverShip(arcade.Sprite):
    def __init__(self, target):
        super().__init__(":resources:images/space_shooter/playerShip1_green.png", scale=0.7)
        self.target = target
        self.center_x = random.randint(80, SCREEN_WIDTH - 80)
        self.center_y = SCREEN_HEIGHT - 80
        self.speed = 1.7
        self.health = 3
        self.fire_timer = 0.0
        self.angle = 180

    def update(self, delta_time=1/60):
        self.fire_timer += delta_time
        if self.target is not None:
            dx = self.target.center_x - self.center_x
            self.center_x += dx * 0.02
            self.center_y += (SCREEN_HEIGHT - 100 - self.center_y) * 0.02

        if self.fire_timer >= 2.0:
            self.fire_timer = 0.0
            if self.target is not None:
                laser = HoverShipLaser(self.center_x, self.center_y - 20, self.target.center_x, self.target.center_y)
                self.parent.hover_laser_list.append(laser)

        if self.left < 0:
            self.left = 0
        if self.right > SCREEN_WIDTH:
            self.right = SCREEN_WIDTH
        if self.top > SCREEN_HEIGHT:
            self.top = SCREEN_HEIGHT

        super().update()


class HoverShipLaser(arcade.Sprite):
    def __init__(self, x, y, target_x, target_y):
        super().__init__(":resources:images/space_shooter/laserRed01.png", scale=1.0)
        self.center_x = x
        self.center_y = y
        self.angle = 180

        dx = target_x - x
        dy = target_y - y
        distance = max((dx * dx + dy * dy) ** 0.5, 1)
        self.change_x = (dx / distance) * 4
        self.change_y = (dy / distance) * 4

    def update(self, delta_time=1/60):
        super().update()
        if self.top < -50 or self.bottom > SCREEN_HEIGHT + 50 or self.left < -50 or self.right > SCREEN_WIDTH + 50:
            self.remove_from_sprite_lists()


class SecondBossSupportShip(arcade.Sprite):
    def __init__(self, x, y, target):
        super().__init__(":resources:images/space_shooter/playerShip2_orange.png", scale=0.7)
        self.target = target
        self.center_x = x
        self.center_y = y
        self.fire_timer = random.uniform(1.0, 3.0)
        self.health = 25
        self.angle = 180
        self.drift_x = random.uniform(-2.0, 2.0)
        self.drift_y = random.uniform(-1.5, 1.5)

    def update(self, delta_time=1/60):
        self.fire_timer += delta_time
        self.center_x += self.drift_x
        self.center_y += self.drift_y

        if self.target is not None:
            dx = self.target.center_x - self.center_x
            self.center_x += dx * 0.015
            self.center_y += (SCREEN_HEIGHT - 150 - self.center_y) * 0.015

        if self.center_x < 40 or self.center_x > SCREEN_WIDTH - 40:
            self.drift_x *= -1
        if self.center_y < 100 or self.center_y > SCREEN_HEIGHT - 50:
            self.drift_y *= -1

        if self.fire_timer >= random.uniform(3.0, 5.0):
            self.fire_timer = 0.0
            if self.target is not None:
                laser = SecondBossSupportLaser(self.center_x, self.center_y - 20, self.target.center_x, self.target.center_y)
                laser.change_x *= 0.8
                laser.change_y *= 0.8
                self.parent.second_boss_laser_list.append(laser)

        if self.left < 0:
            self.left = 0
        if self.right > SCREEN_WIDTH:
            self.right = SCREEN_WIDTH
        if self.top > SCREEN_HEIGHT:
            self.top = SCREEN_HEIGHT

        super().update()


class SecondBossSupportLaser(arcade.SpriteSolidColor):
    def __init__(self, x, y, target_x, target_y):
        super().__init__(8, 28, arcade.color.RED)
        self.center_x = x
        self.center_y = y
        self.angle = 180
        self.is_support_laser = True
        self.damage = 10

        dx = target_x - x
        dy = target_y - y
        distance = max((dx * dx + dy * dy) ** 0.5, 1)
        self.change_x = (dx / distance) * 5
        self.change_y = (dy / distance) * 5

    def update(self, delta_time=1/60):
        super().update()
        if self.top < -50 or self.bottom > SCREEN_HEIGHT + 50 or self.left < -50 or self.right > SCREEN_WIDTH + 50:
            self.remove_from_sprite_lists()


class PurpleBossLaser(arcade.SpriteSolidColor):
    def __init__(self, x, y, target_x, target_y):
        super().__init__(12, 42, arcade.color.PURPLE)
        self.center_x = x
        self.center_y = y
        self.angle = 180

        dx = target_x - x
        dy = target_y - y
        distance = max((dx * dx + dy * dy) ** 0.5, 1)
        self.change_x = (dx / distance) * 7
        self.change_y = (dy / distance) * 7

    def update(self, delta_time=1/60):
        super().update()
        if self.top < -50 or self.bottom > SCREEN_HEIGHT + 50 or self.left < -50 or self.right > SCREEN_WIDTH + 50:
            self.remove_from_sprite_lists()


class BossLaser(arcade.Sprite):
    def __init__(self, x, y, target_x, target_y):
        super().__init__(":resources:images/space_shooter/laserRed01.png", scale=1.0)
        self.center_x = x
        self.center_y = y
        self.angle = 180

        dx = target_x - x
        dy = target_y - y
        distance = max((dx * dx + dy * dy) ** 0.5, 1)
        self.change_x = (dx / distance) * 5
        self.change_y = (dy / distance) * 5

    def update(self, delta_time=1/60):
        super().update()
        if self.top < -50 or self.bottom > SCREEN_HEIGHT + 50 or self.left < -50 or self.right > SCREEN_WIDTH + 50:
            self.remove_from_sprite_lists()


class SecondBoss(arcade.Sprite):
    def __init__(self, target):
        super().__init__(ENEMY_IMAGE, scale=1.3)
        self.target = target
        self.max_health = 300
        self.health = self.max_health
        self.center_x = SCREEN_WIDTH / 2
        self.center_y = SCREEN_HEIGHT - 110
        self.speed = 1.5
        self.fire_timer = 0.0
        self.charge_time = 0.0
        self.is_charging = False
        self.charge_cooldown = 0.0
        self.angle = 180
        self.charge_intensity = 0.0
        self.support_spawned_at_200 = False
        self.missile_timer = 0.0
        self.missile_interval = random.uniform(2.5, 5.0)

    def update(self, delta_time=1/60):
        self.fire_timer += delta_time

        if self.target is not None:
            dx = self.target.center_x - self.center_x
            self.center_x += dx * 0.02
            self.center_y += (SCREEN_HEIGHT - 120 - self.center_y) * 0.02

        if self.health <= 200 and not self.support_spawned_at_200 and self.parent is not None:
            self.support_spawned_at_200 = True
            for side in (0.28, 0.72):
                if len(self.parent.second_boss_support_list) >= 6:
                    break
                support = SecondBossSupportShip(SCREEN_WIDTH * side, SCREEN_HEIGHT - 150, self.target)
                support.parent = self.parent
                self.parent.second_boss_support_list.append(support)

        if self.health <= 100:
            self.missile_timer += delta_time
            if self.missile_timer >= self.missile_interval:
                self.missile_timer = 0.0
                self.missile_interval = random.uniform(2.5, 5.0)
                if self.target is not None:
                    for offset in (-18, 18):
                        missile = HomingMissile(self.center_x + offset, self.center_y - 20, self.target)
                        missile.parent = self.parent
                        self.parent.boss_missile_list.append(missile)

        if self.is_charging:
            self.charge_time += delta_time
            self.charge_intensity = min(1.0, self.charge_time / 1.5)
            self.scale = 1.3 + (0.35 * self.charge_intensity)
            self.color = arcade.color.PURPLE
            if self.charge_time >= 1.5:
                self.is_charging = False
                self.charge_time = 0.0
                self.charge_intensity = 0.0
                self.fire_timer = 0.0
                self.charge_cooldown = 5.0
                if self.target is not None:
                    laser = PurpleBossLaser(self.center_x, self.center_y - 30, self.target.center_x, self.target.center_y)
                    self.parent.second_boss_main_laser_list.append(laser)
        else:
            self.scale = 1.3 + (0.18 * math.sin((self.fire_timer / 15.0) * math.pi * 2))
            self.color = arcade.color.WHITE
            if self.charge_cooldown > 0:
                self.charge_cooldown -= delta_time
            elif self.fire_timer >= 15.0:
                self.fire_timer = 0.0
                self.is_charging = True
                self.charge_time = 0.0
                self.charge_intensity = 0.0

        if self.left < 0:
            self.left = 0
        if self.right > SCREEN_WIDTH:
            self.right = SCREEN_WIDTH
        if self.top > SCREEN_HEIGHT:
            self.top = SCREEN_HEIGHT

        super().update()


class ThirdBossMachineGunLaser(arcade.SpriteSolidColor):
    def __init__(self, x, y, target_x, target_y):
        super().__init__(6, 24, arcade.color.ORANGE_RED)
        self.center_x = x
        self.center_y = y
        self.angle = 180
        self.damage = 5
        self.is_machine_gun_laser = True

        dx = target_x - x
        dy = target_y - y
        distance = max((dx * dx + dy * dy) ** 0.5, 1)
        self.change_x = (dx / distance) * 6
        self.change_y = (dy / distance) * 6

    def update(self, delta_time=1/60):
        super().update()
        if self.top < -50 or self.bottom > SCREEN_HEIGHT + 50 or self.left < -50 or self.right > SCREEN_WIDTH + 50:
            self.remove_from_sprite_lists()


class ThirdBossMachineGunNest(arcade.Sprite):
    def __init__(self, x, y, target, side):
        super().__init__(":resources:images/space_shooter/meteorGrey_big1.png", scale=0.9)
        self.target = target
        self.side = side
        self.center_x = x
        self.center_y = y
        self.fire_timer = 0.0
        self.max_health = 250
        self.health = self.max_health
        self.angle = 180

    def update(self, delta_time=1/60):
        if self.target is not None:
            self.center_x = self.target.center_x + (120 if self.side == "left" else -120)
            self.center_y = self.target.center_y - 10
        self.fire_timer += delta_time
        if self.fire_timer >= 0.6:
            self.fire_timer = 0.0
            if self.parent is not None and self.parent.player is not None:
                target_x = self.parent.player.center_x + random.uniform(-20, 20)
                target_y = self.parent.player.center_y + random.uniform(-15, 15)
                laser = ThirdBossMachineGunLaser(
                    self.center_x,
                    self.center_y - 20,
                    target_x,
                    target_y,
                )
                self.parent.third_boss_machine_gun_laser_list.append(laser)

        if self.health <= 0:
            self.remove_from_sprite_lists()
        super().update()


class ThirdBossSideLaser(arcade.SpriteSolidColor):
    def __init__(self, x, y, target_x, target_y):
        super().__init__(10, 32, arcade.color.CYAN)
        self.center_x = x
        self.center_y = y
        self.angle = 180
        self.damage = 10

        dx = target_x - x
        dy = target_y - y
        distance = max((dx * dx + dy * dy) ** 0.5, 1)
        self.change_x = (dx / distance) * 6.5
        self.change_y = (dy / distance) * 6.5

    def update(self, delta_time=1/60):
        super().update()
        if self.top < -50 or self.bottom > SCREEN_HEIGHT + 50 or self.left < -50 or self.right > SCREEN_WIDTH + 50:
            self.remove_from_sprite_lists()


class ThirdBoss(arcade.Sprite):
    def __init__(self, target):
        super().__init__(ENEMY_IMAGE, scale=1.8)
        self.target = target
        self.max_health = 500
        self.health = self.max_health
        self.center_x = SCREEN_WIDTH / 2
        self.center_y = SCREEN_HEIGHT - 120
        self.speed = 1.3
        self.missile_timer = 0.0
        self.missile_interval = random.uniform(1.0, 3.0)
        self.side_laser_timer = 0.0
        self.side_laser_interval = random.uniform(2.5, 4.0)
        self.spawn_ship_timer = 0.0
        self.spawn_ship_interval = 3.5
        self.angle = 180
        self.can_be_harmed = False

    def update(self, delta_time=1/60):
        nests_alive = len(self.parent.third_boss_nest_list) > 0
        if not nests_alive:
            self.can_be_harmed = True
            if self.target is not None:
                dx = self.target.center_x - self.center_x
                self.center_x += dx * 0.02
                self.center_y += (SCREEN_HEIGHT - 140 - self.center_y) * 0.02

            self.side_laser_timer += delta_time
            if self.side_laser_timer >= self.side_laser_interval:
                self.side_laser_timer = 0.0
                self.side_laser_interval = random.uniform(2.5, 4.0)
                if self.target is not None:
                    for x_offset in (-60, 60):
                        laser = ThirdBossSideLaser(
                            self.center_x + x_offset,
                            self.center_y - 20,
                            self.target.center_x,
                            self.target.center_y,
                        )
                        self.parent.third_boss_machine_gun_laser_list.append(laser)

            self.spawn_ship_timer += delta_time
            if self.spawn_ship_timer >= self.spawn_ship_interval:
                self.spawn_ship_timer = 0.0
                self.parent.enemy_list.append(Enemy(self.target))
        else:
            self.can_be_harmed = False
            self.center_x = SCREEN_WIDTH / 2
            self.center_y = SCREEN_HEIGHT - 120

        self.missile_timer += delta_time
        if self.missile_timer >= self.missile_interval:
            self.missile_timer = 0.0
            self.missile_interval = random.uniform(1.0, 3.0)
            if self.target is not None:
                missile = HomingMissile(self.center_x, self.center_y - 20, self.target)
                self.parent.boss_missile_list.append(missile)

        if self.left < 0:
            self.left = 0
        if self.right > SCREEN_WIDTH:
            self.right = SCREEN_WIDTH
        if self.top > SCREEN_HEIGHT:
            self.top = SCREEN_HEIGHT

        super().update()


class HomingMissile(arcade.Sprite):
    def __init__(self, x, y, target):
        super().__init__(":resources:images/space_shooter/meteorGrey_med1.png", scale=0.5)
        self.center_x = x
        self.center_y = y
        self.target = target
        self.speed = 3.5
        self.angle = 180
        self.change_x = 0
        self.change_y = self.speed

    def update(self, delta_time=1/60):
        if self.target is not None:
            dx = self.target.center_x - self.center_x
            dy = self.target.center_y - self.center_y
            distance = max((dx * dx + dy * dy) ** 0.5, 1)
            desired_x = (dx / distance) * self.speed
            desired_y = (dy / distance) * self.speed
            self.change_x += (desired_x - self.change_x) * 0.08
            self.change_y += (desired_y - self.change_y) * 0.08

        super().update()

        if self.center_y < self.target.center_y - 10:
            self.remove_from_sprite_lists()
        if self.right < -50 or self.left > SCREEN_WIDTH + 50 or self.top < -50 or self.bottom > SCREEN_HEIGHT + 50:
            self.remove_from_sprite_lists()


class Boss(arcade.Sprite):
    def __init__(self, target):
        super().__init__(ENEMY_IMAGE, scale=1.2)
        self.target = target
        self.max_health = 150
        self.health = self.max_health
        self.speed = 2.0
        self.center_x = SCREEN_WIDTH / 2
        self.center_y = SCREEN_HEIGHT - 80
        self.shoot_timer = 0.0
        self.spawn_timer = 0.0
        self.missile_timer = 0.0
        self.stage = 1
        self.angle = 180

    def update(self, delta_time=1/60):
        if self.health <= 100:
            self.stage = 2
        if self.health <= 50:
            self.stage = 3

        if self.target is not None:
            dx = self.target.center_x - self.center_x
            self.center_x += dx * 0.02
            self.center_y += (SCREEN_HEIGHT - 120 - self.center_y) * 0.02

        self.shoot_timer += delta_time
        if self.shoot_timer >= 1.2:
            self.shoot_timer = 0.0
            if self.target is not None:
                laser = BossLaser(self.center_x, self.center_y - 20, self.target.center_x, self.target.center_y)
                self.parent.boss_laser_list.append(laser)

        if self.stage >= 2:
            self.spawn_timer += delta_time
            if self.spawn_timer >= 2.0:
                self.spawn_timer = 0.0
                self.parent.enemy_list.append(Enemy(self.target))

        if self.stage >= 3:
            self.missile_timer += delta_time
            if self.missile_timer >= 10.0:
                self.missile_timer = 0.0
                for offset in (-30, 30):
                    missile = HomingMissile(self.center_x + offset, self.center_y - 20, self.target)
                    self.parent.boss_missile_list.append(missile)

        if self.left < 0:
            self.left = 0
        if self.right > SCREEN_WIDTH:
            self.right = SCREEN_WIDTH
        if self.top > SCREEN_HEIGHT:
            self.top = SCREEN_HEIGHT

        super().update()


class MiniShooter(arcade.Window):

    def __init__(self):
        # Create the game window with a black background.
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        self.background_color = arcade.color.BLACK
        self.menu_click_sound = arcade.load_sound(":resources:sounds/upgrade1.wav")
        self.laser_shoot_sound = arcade.load_sound(":resources:sounds/laser1.wav")
        self.explosion_sound = arcade.load_sound(":resources:sounds/explosion1.wav")
        self.player = None
        self.player_list = None
        self.enemy_list = None
        self.bullet_list = None
        self.explosion_list = None
        self.boss = None
        self.boss_list = None
        self.boss_laser_list = None
        self.boss_missile_list = None
        self.meteor_list = None
        self.hover_ship_list = None
        self.hover_laser_list = None
        self.bomb_enemy_list = None
        self.bomb_list = None
        self.player_position_history = []
        self.second_boss = None
        self.second_boss_support_list = None
        self.second_boss_laser_list = None
        self.second_boss_main_laser_list = None
        self.third_boss = None
        self.third_boss_nest_list = None
        self.third_boss_machine_gun_laser_list = None
        self.third_boss_pending = False
        self.third_boss_spawned = False
        self.third_boss_timer = 0.0
        self.hover_spawn_timer = 0.0
        self.bomb_enemy_spawn_timer = 0.0
        self.boss_approach_text = ""
        self.boss_approach_timer = 0.0
        self.boss_defeat_text = ""
        self.boss_defeat_timer = 0.0
        self.boss_defeated = False
        self.second_boss_pending = False
        self.second_boss_spawned = False
        self.second_boss_timer = 0.0
        self.second_boss_support_spawn_timer = 0.0
        self.spawn_timer = 0.0
        self.meteor_spawn_timer = 0.0
        self.boss_meteor_timer = 0.0
        self.meteor_spawn_delay = random.uniform(10, 20)
        self.game_over = False
        self.paused = False
        self.pause_selection = 0
        self.win_selection = 0
        self.menu_state = "start"
        self.start_menu_selection = 0
        self.trial_selection = 0
        self.trial_mode = False
        self.trial_boss_choice = 0
        self.score = 0
        self.high_score = self.load_high_score()
        self.selected_weapon = 1
        self.space_pressed = False
        self.red_laser_cooldown = 0.0
        self.red_laser_unlocked = False
        self.green_shot_count = 0
        self.green_reload_timer = 0.0
        self.red_fire_timer = 0.0
        self.invincible = False
        self.auto_fire = False
        self.auto_fire_timer = 0.0

    def load_high_score(self):
        try:
            if not os.path.exists(HIGH_SCORE_PATH):
                with open(HIGH_SCORE_PATH, "w", encoding="utf-8") as high_score_file:
                    high_score_file.write("0")
                return 0
            with open(HIGH_SCORE_PATH, "r", encoding="utf-8") as high_score_file:
                value = high_score_file.read().strip()
                return int(value) if value else 0
        except (OSError, ValueError):
            return 0

    def save_high_score(self):
        self.high_score = max(self.high_score, self.score)
        try:
            with open(HIGH_SCORE_PATH, "w", encoding="utf-8") as high_score_file:
                high_score_file.write(str(self.high_score))
        except OSError:
            pass

    def setup(self):
        # Build the player and enemy sprite groups at the start of a new game.
        self.high_score = self.load_high_score()
        self.player = Player()
        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)
        self.enemy_list = arcade.SpriteList()
        self.bullet_list = arcade.SpriteList()
        self.explosion_list = arcade.SpriteList()
        self.boss_list = arcade.SpriteList()
        self.boss_laser_list = arcade.SpriteList()
        self.boss_missile_list = arcade.SpriteList()
        self.meteor_list = arcade.SpriteList()
        self.hover_ship_list = arcade.SpriteList()
        self.hover_laser_list = arcade.SpriteList()
        self.bomb_enemy_list = arcade.SpriteList()
        self.bomb_list = arcade.SpriteList()
        self.player_position_history = []
        self.second_boss_support_list = arcade.SpriteList()
        self.second_boss_laser_list = arcade.SpriteList()
        self.second_boss_main_laser_list = arcade.SpriteList()
        self.third_boss_nest_list = arcade.SpriteList()
        self.third_boss_machine_gun_laser_list = arcade.SpriteList()
        self.boss = None
        self.second_boss = None
        self.third_boss = None
        self.boss_defeated = False
        self.second_boss_pending = False
        self.second_boss_spawned = False
        self.second_boss_timer = 0.0
        self.second_boss_support_spawn_timer = 0.0
        self.third_boss_pending = False
        self.third_boss_spawned = False
        self.third_boss_timer = 0.0
        self.spawn_timer = 0.0
        self.meteor_spawn_timer = 0.0
        self.boss_meteor_timer = 0.0
        self.hover_spawn_timer = 0.0
        self.bomb_enemy_spawn_timer = 0.0
        self.meteor_spawn_delay = random.uniform(10, 20)
        self.game_over = False
        self.paused = False
        self.pause_selection = 0
        self.win_selection = 0
        self.trial_selection = 0
        self.trial_mode = False
        self.trial_boss_choice = 0
        self.score = 0
        self.selected_weapon = 1
        self.space_pressed = False
        self.red_laser_cooldown = 0.0
        self.red_laser_unlocked = False
        self.green_shot_count = 0
        self.green_reload_timer = 0.0
        self.red_fire_timer = 0.0
        self.invincible = False
        self.auto_fire = False
        self.auto_fire_timer = 0.0
        self.hud_laser_texture = arcade.load_texture(":resources:images/space_shooter/laserBlue01.png")

        explosion_sheet = arcade.load_spritesheet(":resources:images/spritesheets/explosion.png")
        self.explosion_textures = explosion_sheet.get_texture_grid(size=(256, 256), columns=16, count=60)

    def spawn_explosion(self, x, y):
        arcade.play_sound(self.explosion_sound, volume=0.30)
        explosion = arcade.Sprite(self.explosion_textures[0], center_x=x, center_y=y, scale=0.4)
        explosion.textures = self.explosion_textures
        explosion.frame_index = 0
        explosion.timer = 0.0
        self.explosion_list.append(explosion)

    def show_boss_approach(self, boss_name):
        self.boss_approach_text = f"{boss_name} APPROACHING"
        self.boss_approach_timer = 5.0

    def show_boss_defeat(self, boss_name):
        self.boss_defeat_text = f"{boss_name} DEFEATED"
        self.boss_defeat_timer = 5.0

    def get_letter_grade(self):
        if self.score >= 100000:
            return "A+"
        elif self.score >= 95000:
            return "A-"
        elif self.score >= 90000:
            return "A"
        elif self.score >= 87500:
            return "B+"
        elif self.score >= 82500:
            return "B"
        elif self.score >= 80000:
            return "B-"
        elif self.score >= 77500:
            return "C+"
        elif self.score >= 72500:
            return "C"
        elif self.score >= 70000:
            return "C-"
        elif self.score >= 67500:
            return "D+"
        elif self.score >= 62500:
            return "D"
        elif self.score >= 60000:
            return "D-"
        return "F"

    def toggle_pause(self):
        if self.game_over:
            return
        self.paused = not self.paused
        if self.paused:
            self.pause_selection = 0
        else:
            self.space_pressed = False

    def select_pause_option(self):
        if self.pause_selection == 0:
            self.paused = False
        elif self.pause_selection == 1:
            self.setup()
            self.paused = False
        elif self.pause_selection == 2:
            self.save_high_score()
            self.menu_state = "start"
            self.paused = False
            self.game_over = False
            self.player = None
            self.player_list = None
            self.enemy_list = arcade.SpriteList()
            self.bullet_list = arcade.SpriteList()
            self.explosion_list = arcade.SpriteList()
            self.boss_list = arcade.SpriteList()
            self.boss_laser_list = arcade.SpriteList()
            self.boss_missile_list = arcade.SpriteList()
            self.meteor_list = arcade.SpriteList()
            self.hover_ship_list = arcade.SpriteList()
            self.hover_laser_list = arcade.SpriteList()
            self.bomb_enemy_list = arcade.SpriteList()
            self.bomb_list = arcade.SpriteList()
            self.second_boss_support_list = arcade.SpriteList()
            self.second_boss_laser_list = arcade.SpriteList()
            self.second_boss_main_laser_list = arcade.SpriteList()
            self.boss = None
            self.second_boss = None

    def start_game(self):
        self.setup()
        self.trial_mode = False
        self.menu_state = "game"

    def start_trial(self, boss_choice):
        self.setup()
        self.trial_mode = True
        self.trial_boss_choice = boss_choice
        if boss_choice == 1:
            self.player.max_health = 150
            self.player.health = self.player.max_health
        elif boss_choice == 2:
            self.player.max_health = 200
            self.player.health = self.player.max_health
        self.menu_state = "game"

    def show_start_menu(self):
        self.menu_state = "start"
        self.start_menu_selection = 0
        self.trial_selection = 0

    def draw_main_menu(self):
        arcade.draw_text("Super Duper Laser Shooter!", SCREEN_WIDTH / 2, SCREEN_HEIGHT - 120,
                         arcade.color.WHITE, 38, anchor_x="center")

        menu_options = ["Play", "Trial", "Look at the Keybinds", "Info", "Leave"]
        menu_x = SCREEN_WIDTH / 2
        menu_y = SCREEN_HEIGHT / 2 + 20
        for index, option in enumerate(menu_options):
            is_selected = index == self.start_menu_selection
            box_left = menu_x - 200
            box_right = menu_x + 200
            box_top = menu_y - index * 75 + 30
            box_bottom = menu_y - index * 75 - 30
            fill_color = arcade.color.WHITE if is_selected else arcade.color.DARK_BLUE
            arcade.draw_lrbt_rectangle_filled(box_left, box_right, box_bottom, box_top, fill_color)
            arcade.draw_lrbt_rectangle_outline(box_left, box_right, box_bottom, box_top, arcade.color.WHITE, border_width=2)
            arcade.draw_text(option, menu_x, (box_top + box_bottom) / 2,
                             arcade.color.BLACK if is_selected else arcade.color.WHITE,
                             18, anchor_x="center", anchor_y="center")

    def draw_trial_menu(self):
        arcade.draw_text("Trial Boss Select", SCREEN_WIDTH / 2, SCREEN_HEIGHT - 120,
                         arcade.color.WHITE, 36, anchor_x="center")

        trial_options = ["Fight First Boss", "Fight Second Boss", "Fight Third Boss", "Back"]
        menu_x = SCREEN_WIDTH / 2
        menu_y = SCREEN_HEIGHT / 2 + 20
        for index, option in enumerate(trial_options):
            is_selected = index == self.trial_selection
            box_left = menu_x - 210
            box_right = menu_x + 210
            box_top = menu_y - index * 75 + 30
            box_bottom = menu_y - index * 75 - 30
            fill_color = arcade.color.WHITE if is_selected else arcade.color.DARK_BLUE
            arcade.draw_lrbt_rectangle_filled(box_left, box_right, box_bottom, box_top, fill_color)
            arcade.draw_lrbt_rectangle_outline(box_left, box_right, box_bottom, box_top, arcade.color.WHITE, border_width=2)
            arcade.draw_text(option, menu_x, (box_top + box_bottom) / 2,
                             arcade.color.BLACK if is_selected else arcade.color.WHITE,
                             18, anchor_x="center", anchor_y="center")

    def draw_info_menu(self):
        arcade.draw_text("Info", SCREEN_WIDTH / 2, SCREEN_HEIGHT - 120,
                         arcade.color.WHITE, 36, anchor_x="center")
        info_lines = [
            "Destroying Meteors gives you extra health.",
            "Meteors have 10 health points.",
            "Trial mode lets you practice any boss.",
            "The red laser can only be unlocked by encountering the 3rd boss",
            "Hit L for Infinite Health and U to unlock the red laser (for testing purposes only!).",
        ]
        start_y = SCREEN_HEIGHT - 180
        for i, line in enumerate(info_lines):
            arcade.draw_text(line, SCREEN_WIDTH / 2, start_y - i * 34,
                             arcade.color.WHITE, 16, anchor_x="center")

        button_x = SCREEN_WIDTH / 2
        button_y = 110
        box_left = button_x - 110
        box_right = button_x + 110
        box_top = button_y + 30
        box_bottom = button_y - 30
        arcade.draw_lrbt_rectangle_filled(box_left, box_right, box_bottom, box_top, arcade.color.WHITE)
        arcade.draw_lrbt_rectangle_outline(box_left, box_right, box_bottom, box_top, arcade.color.WHITE, border_width=2)
        arcade.draw_text("Back", button_x, button_y,
                         arcade.color.BLACK, 20, anchor_x="center", anchor_y="center")

    def draw_keybinds_menu(self):
        arcade.draw_text("Keybinds", SCREEN_WIDTH / 2, SCREEN_HEIGHT - 120,
                         arcade.color.WHITE, 36, anchor_x="center")
        keybind_lines = [
            "Move: Left/Right Arrow",
            "Shoot: Space",
            "Switch Weapon: Q / E",
            "Reload: automatic",
            "Pause: ESC",
            "Restart = R",
            "T = Auto Fire"
            #"Unlock Red Laser: U",
        ]
        start_y = SCREEN_HEIGHT - 170
        for i, line in enumerate(keybind_lines):
            arcade.draw_text(line, SCREEN_WIDTH / 2, start_y - i * 28,
                             arcade.color.WHITE, 16, anchor_x="center")

        button_x = SCREEN_WIDTH / 2
        button_y = 110
        box_left = button_x - 110
        box_right = button_x + 110
        box_top = button_y + 30
        box_bottom = button_y - 30
        arcade.draw_lrbt_rectangle_filled(box_left, box_right, box_bottom, box_top, arcade.color.WHITE)
        arcade.draw_lrbt_rectangle_outline(box_left, box_right, box_bottom, box_top, arcade.color.WHITE, border_width=2)
        arcade.draw_text("Back", button_x, button_y,
                         arcade.color.BLACK, 20, anchor_x="center", anchor_y="center")

    def on_draw(self):
        self.clear()

        if self.menu_state == "start":
            self.draw_main_menu()
            return
        if self.menu_state == "trial_select":
            self.draw_trial_menu()
            return
        if self.menu_state == "keybinds":
            self.draw_keybinds_menu()
            return
        if self.menu_state == "info":
            self.draw_info_menu()
            return
        if self.menu_state in ("trial_win", "game_win"):
            arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT, (0, 0, 0, 180))
            if self.boss_defeat_text:
                arcade.draw_text(self.boss_defeat_text, SCREEN_WIDTH / 2, SCREEN_HEIGHT - 60,
                                arcade.color.WHITE, 20, anchor_x="center", bold=True)
            arcade.draw_text("YOU WIN!", SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 100,
                             arcade.color.WHITE, 42, anchor_x="center")

            win_options = ["Return to Menu", "Keep Playing"]
            menu_x = SCREEN_WIDTH / 2
            menu_y = SCREEN_HEIGHT / 2 + 10
            for index, option in enumerate(win_options):
                is_selected = index == self.win_selection
                box_left = menu_x - 180
                box_right = menu_x + 180
                box_top = menu_y - index * 75 + 30
                box_bottom = menu_y - index * 75 - 30
                fill_color = arcade.color.WHITE if is_selected else arcade.color.DARK_BLUE
                arcade.draw_lrbt_rectangle_filled(box_left, box_right, box_bottom, box_top, fill_color)
                arcade.draw_lrbt_rectangle_outline(box_left, box_right, box_bottom, box_top, arcade.color.WHITE, border_width=2)
                arcade.draw_text(option, menu_x, (box_top + box_bottom) / 2,
                                 arcade.color.BLACK if is_selected else arcade.color.WHITE,
                                 20, anchor_x="center", anchor_y="center")
            return

        if self.player is None:
            return

        if self.boss_approach_timer > 0 and self.boss_approach_text:
            arcade.draw_text(self.boss_approach_text, SCREEN_WIDTH / 2, SCREEN_HEIGHT - 60,
                             arcade.color.WHITE, 20, anchor_x="center", bold=True)
        if self.boss_defeat_timer > 0 and self.boss_defeat_text:
            arcade.draw_text(self.boss_defeat_text, SCREEN_WIDTH / 2, SCREEN_HEIGHT - 60,
                             arcade.color.WHITE, 20, anchor_x="center", bold=True)

        self.enemy_list.draw()
        self.hover_ship_list.draw()
        self.bomb_enemy_list.draw()
        self.bomb_list.draw()
        self.second_boss_support_list.draw()
        self.third_boss_nest_list.draw()
        self.meteor_list.draw()
        self.bullet_list.draw()
        self.boss_list.draw()
        self.boss_laser_list.draw()
        self.hover_laser_list.draw()
        self.second_boss_laser_list.draw()
        self.second_boss_main_laser_list.draw()
        self.third_boss_machine_gun_laser_list.draw()
        self.boss_missile_list.draw()
        self.explosion_list.draw()
        self.player_list.draw()
        self.player.draw_health()  # draw the health bar in the top-left


        if self.paused:
            overlay_color = (0, 0, 0, 180)
            arcade.draw_lrbt_rectangle_filled(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT, overlay_color)
            arcade.draw_text("PAUSED", SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 90,
                             arcade.color.WHITE, 36, anchor_x="center")

            menu_options = ["Resume", "Restart Level", "Main Menu"]
            menu_x = SCREEN_WIDTH / 2
            menu_y = SCREEN_HEIGHT / 2 + 10
            for index, option in enumerate(menu_options):
                is_selected = index == self.pause_selection
                box_left = menu_x - 140
                box_right = menu_x + 140
                box_top = menu_y + (2 - index) * 50 + 10
                box_bottom = menu_y + (2 - index) * 50 - 30
                fill_color = arcade.color.WHITE if is_selected else arcade.color.DARK_BLUE
                arcade.draw_lrbt_rectangle_filled(box_left, box_right, box_bottom, box_top, fill_color)
                arcade.draw_lrbt_rectangle_outline(box_left, box_right, box_bottom, box_top, arcade.color.WHITE, border_width=2)
                arcade.draw_text(option, menu_x, (box_top + box_bottom) / 2, arcade.color.BLACK if is_selected else arcade.color.WHITE,
                                 20, anchor_x="center", anchor_y="center")

        hud_y = 20
        hud_size = 42
        hud_gap = 56
        hud_x_positions = [20, 20 + hud_gap, 20 + hud_gap * 2]
        weapon_colors = [
            (hud_x_positions[0], arcade.color.GREEN),
            (hud_x_positions[1], arcade.color.BLUE),
            (hud_x_positions[2], arcade.color.RED),
        ]
        for index, (x, color) in enumerate(weapon_colors):
            can_select = index != 2 or self.red_laser_unlocked
            box_color = arcade.color.WHITE if index == self.selected_weapon else arcade.color.BLACK
            arcade.draw_lrbt_rectangle_filled(
                x,
                x + hud_size,
                hud_y,
                hud_y + hud_size,
                box_color,
            )
            arcade.draw_lrbt_rectangle_filled(
                x + 2,
                x + hud_size - 2,
                hud_y + 2,
                hud_y + hud_size - 2,
                arcade.color.DARK_BLUE,
            )
            if index == self.selected_weapon:
                arcade.draw_lrbt_rectangle_outline(
                    x + 1,
                    x + hud_size - 1,
                    hud_y + 1,
                    hud_y + hud_size - 1,
                    arcade.color.WHITE,
                    border_width=2,
                )
            if not can_select:
                arcade.draw_text("🔒", x + 12, hud_y + 10, arcade.color.WHITE, 16)
            texture = self.hud_laser_texture
            if index == 2:
                texture = arcade.load_texture(":resources:images/space_shooter/laserRed01.png")
            arcade.draw_texture_rect(
                texture,
                arcade.Rect(0, 0, 0, 0, 18, 18, x + hud_size / 2, hud_y + hud_size / 2),
                angle=90 if index == 2 else 0,
                color=color,
            )

        self.high_score = max(self.high_score, self.score)
        self.save_high_score()
        arcade.draw_text(f"High Score: {self.high_score}", SCREEN_WIDTH - 180, SCREEN_HEIGHT - 60,
                         arcade.color.WHITE, 16, anchor_x="left")
        arcade.draw_text(f"Score: {self.score}", SCREEN_WIDTH - 140, SCREEN_HEIGHT - 30,
                         arcade.color.WHITE, 18, anchor_x="left")

        if self.boss is not None:
            bar_x = SCREEN_WIDTH - 220
            bar_y = 20
            bar_width = 180
            health_ratio = max(0, min(1, self.boss.health / self.boss.max_health))
            arcade.draw_lrbt_rectangle_filled(
                bar_x,
                bar_x + bar_width,
                bar_y,
                bar_y + 20,
                arcade.color.DARK_GRAY,
            )
            arcade.draw_lrbt_rectangle_filled(
                bar_x,
                bar_x + bar_width * health_ratio,
                bar_y,
                bar_y + 20,
                arcade.color.RED,
            )
            arcade.draw_text(
                "BOSS",
                bar_x,
                bar_y + 24,
                arcade.color.WHITE,
                12,
                bold=True,
            )

        if self.third_boss_nest_list and self.third_boss is not None:
            nest_bar_y = 58
            for index, nest in enumerate(self.third_boss_nest_list):
                if nest.health > 0:
                    bar_x = SCREEN_WIDTH - 220
                    bar_width = 180
                    health_ratio = max(0, min(1, nest.health / nest.max_health))
                    if index == 0:
                        nest_bar_y = 58
                    else:
                        nest_bar_y = 78
                    arcade.draw_lrbt_rectangle_filled(bar_x, bar_x + bar_width, nest_bar_y, nest_bar_y + 14, arcade.color.DARK_GRAY)
                    arcade.draw_lrbt_rectangle_filled(bar_x, bar_x + bar_width * health_ratio, nest_bar_y, nest_bar_y + 14, arcade.color.ORANGE)
                    arcade.draw_text(f"Nest {index + 1}", bar_x, nest_bar_y + 18, arcade.color.WHITE, 10)

        # End screen message after player loses.
        if self.game_over:
            grade = self.get_letter_grade()
            arcade.draw_text("GAME OVER - press R", SCREEN_WIDTH / 2,
                             SCREEN_HEIGHT / 2 + 30, arcade.color.ORANGE_RED, 32,
                             anchor_x="center")
            arcade.draw_text(f"Grade: {grade}", SCREEN_WIDTH / 2,
                             SCREEN_HEIGHT / 2 - 10, arcade.color.WHITE, 28,
                             anchor_x="center")

    def spawn_boss(self):
        if self.trial_mode and self.boss is None:
            if self.trial_boss_choice == 0:
                self.boss = Boss(self.player)
                self.boss.parent = self
                self.boss_list.append(self.boss)
                self.boss_laser_list = arcade.SpriteList()
                self.boss_missile_list = arcade.SpriteList()
            elif self.trial_boss_choice == 1:
                self.second_boss = SecondBoss(self.player)
                self.second_boss.parent = self
                self.boss = self.second_boss
                self.boss_list.append(self.second_boss)
                self.second_boss_laser_list = arcade.SpriteList()
                self.second_boss_main_laser_list = arcade.SpriteList()
                self.second_boss_support_list = arcade.SpriteList()
                self.second_boss_support_spawn_timer = 0.0
                self.second_boss_spawned = True
            elif self.trial_boss_choice == 2:
                self.third_boss = ThirdBoss(self.player)
                self.third_boss.parent = self
                self.boss = self.third_boss
                self.boss_list.append(self.third_boss)
                self.third_boss_nest_list = arcade.SpriteList()
                self.third_boss_machine_gun_laser_list = arcade.SpriteList()
                self.third_boss_spawned = True
                self.third_boss_pending = False
                left_nest = ThirdBossMachineGunNest(SCREEN_WIDTH / 2 - 160, SCREEN_HEIGHT - 120, self.third_boss, "left")
                right_nest = ThirdBossMachineGunNest(SCREEN_WIDTH / 2 + 160, SCREEN_HEIGHT - 120, self.third_boss, "right")
                left_nest.parent = self
                right_nest.parent = self
                self.third_boss_nest_list.append(left_nest)
                self.third_boss_nest_list.append(right_nest)
                self.player.health = self.player.max_health
                self.red_laser_unlocked = True
            return

        if self.boss is None and not self.boss_defeated and self.score >= 2500:
            self.boss = Boss(self.player)
            self.boss.parent = self
            self.boss_list.append(self.boss)
            self.boss_laser_list = arcade.SpriteList()
            self.boss_missile_list = arcade.SpriteList()

        if self.boss is None and self.boss_defeated and self.second_boss_pending and not self.second_boss_spawned and self.second_boss_timer >= 60:
            self.second_boss = SecondBoss(self.player)
            self.second_boss.parent = self
            self.boss = self.second_boss
            self.boss_list.append(self.second_boss)
            self.second_boss_laser_list = arcade.SpriteList()
            self.second_boss_main_laser_list = arcade.SpriteList()
            self.second_boss_support_list = arcade.SpriteList()
            self.second_boss_support_spawn_timer = 0.0
            self.second_boss_spawned = True

    def spawn_third_boss(self):
        if self.third_boss is not None or self.third_boss_spawned:
            return
        self.third_boss = ThirdBoss(self.player)
        self.third_boss.parent = self
        self.boss = self.third_boss
        self.boss_list.append(self.third_boss)
        self.third_boss_nest_list = arcade.SpriteList()
        self.third_boss_machine_gun_laser_list = arcade.SpriteList()
        left_nest = ThirdBossMachineGunNest(SCREEN_WIDTH / 2 - 160, SCREEN_HEIGHT - 120, self.third_boss, "left")
        right_nest = ThirdBossMachineGunNest(SCREEN_WIDTH / 2 + 160, SCREEN_HEIGHT - 120, self.third_boss, "right")
        left_nest.parent = self
        right_nest.parent = self
        self.third_boss_nest_list.append(left_nest)
        self.third_boss_nest_list.append(right_nest)
        self.third_boss_spawned = True
        self.player.health = self.player.max_health
        self.red_laser_unlocked = True

    def spawn_meteor(self):
        meteor = Meteor()
        self.meteor_list.append(meteor)

    def on_update(self, delta_time):
        if self.menu_state != "game" or self.game_over or self.paused:
            return

        if self.player is not None:
            self.player_position_history.append((self.player.center_x, self.player.center_y))
            if len(self.player_position_history) > 20:
                self.player_position_history.pop(0)

        if self.boss_approach_timer > 0:
            self.boss_approach_timer = max(0.0, self.boss_approach_timer - delta_time)
            if self.boss_approach_timer == 0:
                self.boss_approach_text = ""
        if self.boss_defeat_timer > 0:
            self.boss_defeat_timer = max(0.0, self.boss_defeat_timer - delta_time)
            if self.boss_defeat_timer == 0:
                self.boss_defeat_text = ""

        if self.second_boss_pending and self.boss is None and not self.second_boss_spawned:
            self.second_boss_timer += delta_time
            if self.second_boss_timer >= 55 and not self.boss_approach_text:
                self.show_boss_approach("SECOND BOSS")
        if self.third_boss_pending and not self.third_boss_spawned and self.boss is None:
            self.third_boss_timer += delta_time
            if self.third_boss_timer >= 85 and not self.boss_approach_text:
                self.show_boss_approach("THIRD BOSS")
            if self.third_boss_timer >= 90:
                self.spawn_third_boss()

        self.spawn_boss()

        if self.boss is None:
            self.bomb_enemy_list.update()
            self.bomb_list.update()
            if self.player is not None:
                self.bomb_enemy_spawn_timer = getattr(self, "bomb_enemy_spawn_timer", 0.0) + delta_time
                if self.bomb_enemy_spawn_timer >= random.uniform(10.0, 15.0):
                    self.bomb_enemy_spawn_timer = 0.0
                    bomb_enemy = BombStrikeEnemy(self.player)
                    bomb_enemy.parent = self
                    self.bomb_enemy_list.append(bomb_enemy)

        if self.boss is None:
            self.meteor_spawn_timer += delta_time
            if self.meteor_spawn_timer >= self.meteor_spawn_delay:
                self.meteor_spawn_timer = 0.0
                self.meteor_spawn_delay = random.uniform(10, 20)
                self.spawn_meteor()

        if self.second_boss is not None and self.second_boss.health <= 200 and self.second_boss.support_spawned_at_200 and len(self.second_boss_support_list) < 6:
            self.second_boss_support_spawn_timer += delta_time
            if self.second_boss_support_spawn_timer >= 20.0:
                self.second_boss_support_spawn_timer = 0.0
                for side in (0.28, 0.72):
                    if len(self.second_boss_support_list) >= 6:
                        break
                    support = SecondBossSupportShip(SCREEN_WIDTH * side, SCREEN_HEIGHT - 150, self.player)
                    support.parent = self
                    self.second_boss_support_list.append(support)

        self.hover_spawn_timer += delta_time
        if self.boss is None and len(self.hover_ship_list) < 5 and self.hover_spawn_timer >= 10.0:
            self.hover_spawn_timer = 0.0
            hover_ship = HoverShip(self.player)
            hover_ship.parent = self
            self.hover_ship_list.append(hover_ship)

        # Spawn enemies at a timed interval.
        self.spawn_timer += delta_time
        spawn_interval = ENEMY_SPAWN_SECONDS
        if self.boss_defeated and self.second_boss_pending and self.boss is None:
            spawn_interval = ENEMY_SPAWN_SECONDS * 2
        elif self.boss_defeated and not self.second_boss_pending and self.boss is None and self.third_boss is None:
            spawn_interval = ENEMY_SPAWN_SECONDS / 3

        if self.spawn_timer >= spawn_interval and self.boss is None:
            self.spawn_timer = 0.0
            spawn_count = 2 if self.boss_defeated or self.score >= 2500 else 1
            for _ in range(spawn_count):
                self.enemy_list.append(Enemy(self.player))

        self.red_laser_cooldown = max(0.0, self.red_laser_cooldown - delta_time)
        self.green_reload_timer = max(0.0, self.green_reload_timer - delta_time)
        self.red_fire_timer = max(0.0, self.red_fire_timer - delta_time)
        self.auto_fire_timer = max(0.0, self.auto_fire_timer - delta_time)

        for bomber in list(self.bomb_enemy_list):
            if bomber.health <= 0:
                bomber.remove_from_sprite_lists()
                self.spawn_explosion(bomber.center_x, bomber.center_y)
                self.score += 250

        if self.boss is not None and self.bomb_enemy_list:
            for bomber in list(self.bomb_enemy_list):
                bomber.remove_from_sprite_lists()
            self.bomb_enemy_list = arcade.SpriteList()

        if self.auto_fire and self.auto_fire_timer <= 0:
            self.auto_fire_timer = 0.25
            if self.selected_weapon == 0:
                if self.green_reload_timer <= 0.0:
                    for drift in (-18, -9, 9, 18):
                        bullet = Bullet(
                            self.player.center_x + drift,
                            self.player.top,
                            color=arcade.color.GREEN,
                            speed=9,
                            drift_x=drift * 0.25,
                            image_path=":resources:images/space_shooter/laserBlue01.png",
                        )
                        self.bullet_list.append(bullet)
                    arcade.play_sound(self.laser_shoot_sound, volume=0.25)
                    self.green_shot_count += 1
                    if self.green_shot_count >= 5:
                        self.green_shot_count = 0
                        self.green_reload_timer = 2.0
            elif self.selected_weapon == 1:
                bullet = Bullet(self.player.center_x, self.player.top, color=arcade.color.BLUE, speed=9)
                self.bullet_list.append(bullet)
                arcade.play_sound(self.laser_shoot_sound, volume=0.25)
            elif self.selected_weapon == 2 and self.red_laser_unlocked:
                if self.red_laser_cooldown <= 0.0:
                    beam = RedLaserBeam(self.player.center_x, self.player.top)
                    self.bullet_list.append(beam)
                    arcade.play_sound(self.laser_shoot_sound, volume=0.25)
                    self.red_laser_cooldown = 0.05
                    self.red_fire_timer += self.red_laser_cooldown
                    if self.red_fire_timer >= 5.0:
                        self.red_fire_timer = 0.0
                        self.red_laser_cooldown = 3.0

        if self.selected_weapon == 2 and self.space_pressed and self.red_laser_cooldown == 0 and self.red_laser_unlocked:
            beam = RedLaserBeam(self.player.center_x, self.player.top)
            self.bullet_list.append(beam)
            arcade.play_sound(self.laser_shoot_sound, volume=0.25)
            self.red_laser_cooldown = 0.05
            self.red_fire_timer += self.red_laser_cooldown
            if self.red_fire_timer >= 5.0:
                self.red_fire_timer = 0.0
                self.red_laser_cooldown = 3.0

        # Update everything in the game.
        self.player_list.update()
        self.enemy_list.update()
        self.hover_ship_list.update()
        self.second_boss_support_list.update()
        self.third_boss_nest_list.update()
        self.meteor_list.update()
        self.bullet_list.update()
        self.boss_list.update()
        self.boss_laser_list.update()
        self.hover_laser_list.update()
        self.second_boss_laser_list.update()
        self.second_boss_main_laser_list.update()
        self.third_boss_machine_gun_laser_list.update()
        self.boss_missile_list.update()
        if self.boss is not None:
            self.boss.update(delta_time)

        # Update explosion animations
        for explosion in self.explosion_list:
            explosion.timer += delta_time
            if explosion.timer >= 0.04:
                explosion.timer = 0.0
                explosion.frame_index += 1
                if explosion.frame_index < len(explosion.textures):
                    explosion.texture = explosion.textures[explosion.frame_index]
                else:
                    explosion.remove_from_sprite_lists()

        # Check bullet-enemy collisions.
        for bullet in list(self.bullet_list):
            hit_enemies = list(arcade.check_for_collision_with_list(bullet, self.enemy_list))
            for enemy in hit_enemies:
                bullet.remove_from_sprite_lists()
                enemy.remove_from_sprite_lists()
                self.spawn_explosion(enemy.center_x, enemy.center_y)
                self.score += 100

            hit_hover_ships = list(arcade.check_for_collision_with_list(bullet, self.hover_ship_list))
            for hover_ship in hit_hover_ships:
                bullet.remove_from_sprite_lists()
                hover_ship.health -= 1
                if hover_ship.health <= 0:
                    hover_ship.remove_from_sprite_lists()
                    self.spawn_explosion(hover_ship.center_x, hover_ship.center_y)
                    self.score += 300

            hit_bombers = list(arcade.check_for_collision_with_list(bullet, self.bomb_enemy_list))
            for bomber in hit_bombers:
                bullet.remove_from_sprite_lists()
                bomber.health -= 1
                if bomber.health <= 0:
                    bomber.remove_from_sprite_lists()
                    self.spawn_explosion(bomber.center_x, bomber.center_y)
                    self.score += 250

            hit_meteors = list(arcade.check_for_collision_with_list(bullet, self.meteor_list))
            for meteor in hit_meteors:
                bullet.remove_from_sprite_lists()
                meteor.health -= 1
                if meteor.health <= 0:
                    meteor.remove_from_sprite_lists()
                    self.spawn_explosion(meteor.center_x, meteor.center_y)
                    self.score += 1000
                    self.player.add_extra_hp()

            if self.boss is not None and arcade.check_for_collision(bullet, self.boss):
                if self.third_boss is not None and not self.third_boss.can_be_harmed:
                    bullet.remove_from_sprite_lists()
                else:
                    bullet.remove_from_sprite_lists()
                    self.boss.health -= 1
                    self.score += 100
                    if self.boss.health <= 0:
                        self.boss.remove_from_sprite_lists()
                        if self.boss in self.boss_list:
                            self.boss_list.remove(self.boss)
                        self.player.on_boss_defeat()
                        self.spawn_explosion(self.boss.center_x, self.boss.center_y)
                        self.score += 50000
                        defeated_boss = self.boss
                        self.boss = None
                        if defeated_boss == self.second_boss:
                            self.show_boss_defeat("SECOND BOSS")
                            for support_ship in list(self.second_boss_support_list):
                                support_ship.remove_from_sprite_lists()
                            self.second_boss = None
                            self.second_boss_pending = False
                            self.second_boss_spawned = False
                            self.second_boss_timer = 0.0
                            self.second_boss_support_spawn_timer = 0.0
                            self.third_boss_pending = True
                            self.third_boss_timer = 0.0
                        else:
                            self.show_boss_defeat("BOSS")
                            self.boss_defeated = True
                            self.second_boss_pending = True
                            self.second_boss_spawned = False
                            self.second_boss_timer = 0.0
                            self.second_boss_support_spawn_timer = 0.0
                            self.red_laser_unlocked = False
                        self.spawn_timer = 0.0

                        if self.trial_mode:
                            self.save_high_score()
                            self.show_start_menu()
                            self.paused = False
                            self.game_over = False

            if self.third_boss is not None:
                hit_nests = list(arcade.check_for_collision_with_list(bullet, self.third_boss_nest_list))
                for nest in hit_nests:
                    if self.third_boss is not None and not self.third_boss.can_be_harmed:
                        bullet.remove_from_sprite_lists()
                    nest.health -= 1
                    if nest.health <= 0:
                        nest.remove_from_sprite_lists()
                        self.spawn_explosion(nest.center_x, nest.center_y)
                        self.score += 1000
                    if self.third_boss is not None and len(self.third_boss_nest_list) == 0:
                        self.third_boss.can_be_harmed = True

            if self.second_boss is None or self.second_boss.health <= 0:
                hit_support_ships = list(arcade.check_for_collision_with_list(bullet, self.second_boss_support_list))
                for support_ship in hit_support_ships:
                    bullet.remove_from_sprite_lists()
                    support_ship.remove_from_sprite_lists()
                    self.spawn_explosion(support_ship.center_x, support_ship.center_y)
                    self.score += 500

            if self.third_boss is not None and arcade.check_for_collision(bullet, self.third_boss):
                if self.third_boss.can_be_harmed:
                    bullet.remove_from_sprite_lists()
                    self.third_boss.health -= 1
                    self.score += 100
                    if self.third_boss.health <= 0:
                        self.third_boss.remove_from_sprite_lists()
                        if self.third_boss in self.boss_list:
                            self.boss_list.remove(self.third_boss)
                        self.spawn_explosion(self.third_boss.center_x, self.third_boss.center_y)
                        self.score += 50000
                        self.boss = None
                        self.third_boss = None
                        self.third_boss_spawned = False
                        self.third_boss_pending = False
                        self.third_boss_timer = 0.0
                        self.show_boss_defeat("THIRD BOSS")
                        if self.trial_mode:
                            self.save_high_score()
                            self.show_start_menu()
                        else:
                            self.win_selection = 0
                            self.menu_state = "game_win"
                        self.paused = False
                        self.game_over = False
                else:
                    bullet.remove_from_sprite_lists()

            hit_missiles = list(arcade.check_for_collision_with_list(bullet, self.boss_missile_list))
            for missile in hit_missiles:
                missile.remove_from_sprite_lists()
                bullet.remove_from_sprite_lists()
                self.score += 50

        # Check boss laser collisions with player.
        for laser in list(self.boss_laser_list):
            if arcade.check_for_collision(laser, self.player):
                laser.remove_from_sprite_lists()
                self.player.take_damage(20)

        for missile in list(self.boss_missile_list):
            if arcade.check_for_collision(missile, self.player):
                missile.remove_from_sprite_lists()
                self.player.take_damage(20)

        # Check collisions between the player and the enemies.
        for enemy in list(arcade.check_for_collision_with_list(self.player, self.enemy_list)):
            enemy.remove_from_sprite_lists()
            self.player.take_damage(20)

        for meteor in list(arcade.check_for_collision_with_list(self.player, self.meteor_list)):
            meteor.remove_from_sprite_lists()
            self.player.take_damage(20)

        for hover_ship in list(arcade.check_for_collision_with_list(self.player, self.hover_ship_list)):
            hover_ship.remove_from_sprite_lists()
            self.player.take_damage(20)

        for laser in list(self.hover_laser_list):
            if arcade.check_for_collision(laser, self.player):
                laser.remove_from_sprite_lists()
                self.player.take_damage(20)

        for laser in list(self.second_boss_laser_list):
            if arcade.check_for_collision(laser, self.player):
                laser.remove_from_sprite_lists()
                self.player.take_damage(getattr(laser, "damage", 10))

        for laser in list(self.second_boss_main_laser_list):
            if arcade.check_for_collision(laser, self.player):
                laser.remove_from_sprite_lists()
                self.player.health = 0
                self.game_over = True

        for laser in list(self.third_boss_machine_gun_laser_list):
            if arcade.check_for_collision(laser, self.player):
                laser.remove_from_sprite_lists()
                self.player.take_damage(getattr(laser, "damage", 5))

        for support_ship in list(arcade.check_for_collision_with_list(self.player, self.second_boss_support_list)):
            if self.second_boss is not None:
                support_ship.remove_from_sprite_lists()
                self.player.take_damage(10)

        if self.player.health <= 0:
            self.game_over = True

        if self.invincible and self.player.health < self.player.max_health:
            self.player.health = self.player.max_health

    def on_close(self):
        self.save_high_score()
        super().on_close()

    def on_key_press(self, key, modifiers):
        if self.menu_state == "start":
            if key in (arcade.key.UP, arcade.key.W):
                self.start_menu_selection = max(0, self.start_menu_selection - 1)
                arcade.play_sound(self.menu_click_sound, volume=0.35)
            elif key in (arcade.key.DOWN, arcade.key.S):
                self.start_menu_selection = min(4, self.start_menu_selection + 1)
                arcade.play_sound(self.menu_click_sound, volume=0.35)
            elif key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                arcade.play_sound(self.menu_click_sound, volume=0.35)
                if self.start_menu_selection == 0:
                    self.start_game()
                elif self.start_menu_selection == 1:
                    self.menu_state = "trial_select"
                elif self.start_menu_selection == 2:
                    self.menu_state = "keybinds"
                elif self.start_menu_selection == 3:
                    self.menu_state = "info"
                elif self.start_menu_selection == 4:
                    self.close()
            return

        if self.menu_state == "trial_select":
            if key in (arcade.key.UP, arcade.key.W):
                self.trial_selection = max(0, self.trial_selection - 1)
                arcade.play_sound(self.menu_click_sound, volume=0.35)
            elif key in (arcade.key.DOWN, arcade.key.S):
                self.trial_selection = min(3, self.trial_selection + 1)
                arcade.play_sound(self.menu_click_sound, volume=0.35)
            elif key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                arcade.play_sound(self.menu_click_sound, volume=0.35)
                if self.trial_selection == 0:
                    self.start_trial(0)
                elif self.trial_selection == 1:
                    self.start_trial(1)
                elif self.trial_selection == 2:
                    self.start_trial(2)
                elif self.trial_selection == 3:
                    self.menu_state = "start"
            return

        if self.menu_state in ("keybinds", "info"):
            if key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE, arcade.key.ESCAPE):
                arcade.play_sound(self.menu_click_sound, volume=0.35)
                self.menu_state = "start"
            return

        if self.menu_state in ("trial_win", "game_win"):
            if key in (arcade.key.UP, arcade.key.W):
                self.win_selection = max(0, self.win_selection - 1)
                arcade.play_sound(self.menu_click_sound, volume=0.35)
            elif key in (arcade.key.DOWN, arcade.key.S):
                self.win_selection = min(1, self.win_selection + 1)
                arcade.play_sound(self.menu_click_sound, volume=0.35)
            elif key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                arcade.play_sound(self.menu_click_sound, volume=0.35)
                if self.win_selection == 0:
                    self.show_start_menu()
                else:
                    self.trial_mode = False
                    self.trial_boss_choice = 0
                    self.menu_state = "game"
                    self.game_over = False
                    self.paused = False
            elif key == arcade.key.R and self.menu_state == "trial_win":
                self.start_trial(self.trial_boss_choice)
            return

        if key == arcade.key.ESCAPE:
            if not self.game_over:
                self.toggle_pause()
            return

        if self.paused:
            if key in (arcade.key.UP, arcade.key.W):
                self.pause_selection = max(0, self.pause_selection - 1)
                return
            elif key in (arcade.key.DOWN, arcade.key.S):
                self.pause_selection = min(2, self.pause_selection + 1)
                return
            elif key in (arcade.key.ENTER, arcade.key.RETURN, arcade.key.SPACE):
                self.select_pause_option()
                return
            return

        if key == arcade.key.R:
            if not self.game_over:
                return
            if self.trial_mode:
                self.start_trial(self.trial_boss_choice)
            else:
                self.setup()
            return
        elif key == arcade.key.U:
            self.red_laser_unlocked = not self.red_laser_unlocked
            if self.selected_weapon == 2 and not self.red_laser_unlocked:
                self.selected_weapon = 1
            return
        elif key == arcade.key.L:
            self.invincible = not self.invincible
            if self.invincible and self.player is not None:
                self.player.health = self.player.max_health
            return
        elif key == arcade.key.T:
            self.auto_fire = not self.auto_fire
            self.auto_fire_timer = 0.0
            self.space_pressed = False
            return

        if key == arcade.key.LEFT:
            self.player.change_x = -self.player.speed
        elif key == arcade.key.RIGHT:
            self.player.change_x = self.player.speed
        elif key == arcade.key.Q:
            target_index = max(0, self.selected_weapon - 1)
            if target_index == 2 and not self.red_laser_unlocked:
                return
            self.selected_weapon = target_index
        elif key == arcade.key.E:
            target_index = min(2, self.selected_weapon + 1)
            if target_index == 2 and not self.red_laser_unlocked:
                return
            self.selected_weapon = target_index
        elif key == arcade.key.SPACE:
            if self.auto_fire:
                self.auto_fire = False
                self.auto_fire_timer = 0.0
            if self.selected_weapon == 2 and not self.red_laser_unlocked:
                return
            self.space_pressed = True
            if self.selected_weapon == 0:
                if self.green_reload_timer > 0.0:
                    return
                for drift in (-18, -9, 9, 18):
                    bullet = Bullet(
                        self.player.center_x + drift,
                        self.player.top,
                        color=arcade.color.GREEN,
                        speed=9,
                        drift_x=drift * 0.25,
                        image_path=":resources:images/space_shooter/laserBlue01.png",
                    )
                    self.bullet_list.append(bullet)
                arcade.play_sound(self.laser_shoot_sound, volume=0.25)
                self.green_shot_count += 1
                if self.green_shot_count >= 5:
                    self.green_shot_count = 0
                    self.green_reload_timer = 2.0
            elif self.selected_weapon == 1:
                bullet = Bullet(self.player.center_x, self.player.top, color=arcade.color.BLUE, speed=9)
                self.bullet_list.append(bullet)
                arcade.play_sound(self.laser_shoot_sound, volume=0.25)
            elif self.selected_weapon == 2:
                if self.red_laser_cooldown > 0.0:
                    return
                self.red_laser_cooldown = 0.0

    def on_key_release(self, key, modifiers):
        # Stop movement when the key is released.
        if self.player is None:
            return

        if key in (arcade.key.LEFT, arcade.key.RIGHT):
            self.player.change_x = 0
        elif key == arcade.key.SPACE:
            self.space_pressed = False


def main():
    window = MiniShooter()
    window.show_start_menu()
    arcade.run()


if __name__ == "__main__":
    main()
