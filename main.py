# main.py
import arcade
import random
import os

SCREEN_WIDTH = 600
SCREEN_HEIGHT = 800
SCREEN_TITLE = "Fighter Plane Shooting Game"

PLAYER_SPEED = 5
BULLET_SPEED = 8
ENEMY_SPEED = 2


def load_sprite_path(local_path: str, resource_path: str) -> str:
    """
    Prefer a local sprite file if it exists (relative to this script).
    Otherwise return the Arcade resource path.
    """
    # Resolve local path relative to script
    base = os.path.dirname(os.path.abspath(__file__))
    local_full = os.path.join(base, local_path)
    if os.path.exists(local_full):
        return local_full
    return resource_path


class FighterGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.AIR_SUPERIORITY_BLUE)

        # Sprite lists
        self.player_list = None
        self.enemy_list = None
        self.bullet_list = None

        # Player sprite
        self.player_sprite = None

        # Score
        self.score = 0

    def setup(self):
        # Sprite lists
        self.player_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        self.bullet_list = arcade.SpriteList()

        # Choose sprites: prefer local sprites/playerShip1_orange.png if present
        player_path = load_sprite_path(
            "sprites/playerShip1_orange.png",
            ":resources:images/space_shooter/playerShip1_orange.png",
        )
        enemy_path = load_sprite_path(
            "sprites/playerShip3_green.png",
            ":resources:images/space_shooter/playerShip3_green.png",
        )
        bullet_path = load_sprite_path(
            "sprites/laserRed01.png",
            ":resources:images/space_shooter/laserRed01.png",
        )

        # Player sprite
        self.player_sprite = arcade.Sprite(player_path, 0.75)
        self.player_sprite.center_x = SCREEN_WIDTH // 2
        self.player_sprite.center_y = 80
        self.player_list.append(self.player_sprite)

        # Save the paths for later use (firing/spawning)
        self._enemy_path = enemy_path
        self._bullet_path = bullet_path

        # Spawn initial enemies
        for _ in range(8):
            self.spawn_enemy()

        # Score reset
        self.score = 0

    def spawn_enemy(self):
        enemy = arcade.Sprite(self._enemy_path, 0.5)
        enemy.center_x = random.randint(40, SCREEN_WIDTH - 40)
        enemy.center_y = random.randint(SCREEN_HEIGHT + 40, SCREEN_HEIGHT + 300)
        enemy.change_y = -ENEMY_SPEED
        self.enemy_list.append(enemy)

    def on_draw(self):
        self.clear()

        self.player_list.draw()
        self.enemy_list.draw()
        self.bullet_list.draw()

        # Draw score
        arcade.draw_text(f"Score: {self.score}", 10, SCREEN_HEIGHT - 30, arcade.color.WHITE, 20)

    def on_update(self, delta_time):
        # Update all sprite lists
        self.player_list.update()
        self.enemy_list.update()
        self.bullet_list.update()

        # Remove bullets that go off-screen
        for bullet in list(self.bullet_list):
            if bullet.bottom > SCREEN_HEIGHT:
                bullet.remove_from_sprite_lists()

        # Respawn enemies that pass bottom
        for enemy in list(self.enemy_list):
            if enemy.top < 0:
                enemy.remove_from_sprite_lists()
                self.spawn_enemy()

        # Check collisions: bullets vs enemies
        # Modern Arcade: check collisions per bullet using check_for_collision_with_lists
        bullets_to_remove = set()
        enemies_to_remove = set()

        for bullet in list(self.bullet_list):
            # Returns a list of sprites collided with this bullet from the provided sprite lists
            hit_list = arcade.check_for_collision_with_lists(bullet, [self.enemy_list])
            if hit_list:
                bullets_to_remove.add(bullet)
                for enemy in hit_list:
                    enemies_to_remove.add(enemy)

        # Remove collected enemies and bullets (avoid mutating while iterating)
        for bullet in bullets_to_remove:
            if bullet in self.bullet_list:
                bullet.remove_from_sprite_lists()

        for enemy in enemies_to_remove:
            if enemy in self.enemy_list:
                enemy.remove_from_sprite_lists()
                # reward & spawn replacement
                self.score += 1
                self.spawn_enemy()

    def on_key_press(self, key, modifiers):
        if key == arcade.key.LEFT:
            self.player_sprite.change_x = -PLAYER_SPEED
        elif key == arcade.key.RIGHT:
            self.player_sprite.change_x = PLAYER_SPEED
        elif key == arcade.key.SPACE:
            self.fire_bullet()

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.LEFT, arcade.key.RIGHT):
            self.player_sprite.change_x = 0

    def fire_bullet(self):
        bullet = arcade.Sprite(self._bullet_path, 0.8)
        bullet.center_x = self.player_sprite.center_x
        bullet.bottom = self.player_sprite.top
        bullet.change_y = BULLET_SPEED
        self.bullet_list.append(bullet)


def main():
    game = FighterGame()
    game.setup()
    arcade.run()


if __name__ == "__main__":
    main()
