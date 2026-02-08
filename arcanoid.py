import arcade
import random
import math

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Arcanoid"
BALL_RADIUS = 10
PADDLE_WIDTH = 100
PADDLE_HEIGHT = 20
BRICK_WIDTH = 60
BRICK_HEIGHT = 30
BRICK_GAP = 5
ROW_COUNT = 3
COL_COUNT = 12
BALL_SPEED_LEVEL_1 = 180
BALL_SPEED_LEVEL_2 = 220
PADDLE_SPEED = 350


class Ball(arcade.SpriteCircle):
    def __init__(self, radius, color):
        super().__init__(radius, color)
        self.change_x = 0
        self.change_y = 0
        self.radius = radius
        self.active = False


class Brick(arcade.SpriteSolidColor):
    def __init__(self, width, height, color, hits_required=1):
        super().__init__(width, height, color)
        self.hits_required = hits_required
        self.hits = 0
        self.max_hits = hits_required
        self.original_color = color


class MyGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        self.level_backgrounds = {
            1: arcade.color.DIM_GRAY,
            2: arcade.color.LIGHT_BLUE
        }
        arcade.set_background_color(self.level_backgrounds[1])

        self.ball_list = None
        self.brick_list = None
        self.paddle_list = None
        self.all_sprites = None

        self.level = 1
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.level_complete = False
        self.game_started = False
        self.start_message = "Move the platform to start!"
        self.current_ball_speed = BALL_SPEED_LEVEL_1

        self.sound_hit = None
        self.sound_brick = None
        self.sound_lose = None
        self.sound_win = None

        self.shake_offset = (0, 0)
        self.shake_time = 0

    def setup_level(self, level_num):
        self.ball_list = arcade.SpriteList()
        self.brick_list = arcade.SpriteList()
        self.paddle_list = arcade.SpriteList()
        self.all_sprites = arcade.SpriteList()

        arcade.set_background_color(self.level_backgrounds[level_num])

        if level_num == 1:
            self.current_ball_speed = BALL_SPEED_LEVEL_1
        else:
            self.current_ball_speed = BALL_SPEED_LEVEL_2

        self.paddle = arcade.SpriteSolidColor(PADDLE_WIDTH, PADDLE_HEIGHT, arcade.color.DARK_SLATE_GRAY)
        self.paddle.center_x = SCREEN_WIDTH // 2
        self.paddle.center_y = 50
        self.paddle_list.append(self.paddle)
        self.all_sprites.append(self.paddle)

        ball = Ball(BALL_RADIUS, arcade.color.WHITE)
        ball.center_x = SCREEN_WIDTH // 2
        ball.center_y = 100
        self.ball_list.append(ball)
        self.all_sprites.append(ball)

        brick_colors = [
            (arcade.color.WHITE, 1),
            (arcade.color.GRAY, 2)
        ]

        total_bricks = 0
        for row in range(ROW_COUNT):
            for col in range(COL_COUNT):
                color, hits_required = random.choice(brick_colors)

                brick = Brick(BRICK_WIDTH, BRICK_HEIGHT, color, hits_required)
                x_pos = (col * (BRICK_WIDTH + BRICK_GAP)) + BRICK_WIDTH // 2 + 15
                brick.center_x = x_pos
                brick.center_y = SCREEN_HEIGHT - 80 - row * (BRICK_HEIGHT + BRICK_GAP)
                self.brick_list.append(brick)
                self.all_sprites.append(brick)
                total_bricks += 1

    def setup(self):
        self.setup_level(1)

        self.sound_hit = arcade.Sound(":resources:sounds/hit2.wav")
        self.sound_brick = arcade.Sound(":resources:sounds/hit3.wav")
        self.sound_lose = arcade.Sound(":resources:sounds/gameover2.wav")
        self.sound_win = arcade.Sound(":resources:sounds/upgrade2.wav")

    def on_draw(self):
        self.clear()

        if self.shake_time > 0:
            self.shake_time -= 1
            self.shake_offset = (random.randint(-5, 5), random.randint(-5, 5))
        else:
            self.shake_offset = (0, 0)

        for sprite in self.all_sprites:
            sprite.center_x += self.shake_offset[0]
            sprite.center_y += self.shake_offset[1]

        self.brick_list.draw()
        self.ball_list.draw()
        self.paddle_list.draw()

        for sprite in self.all_sprites:
            sprite.center_x -= self.shake_offset[0]
            sprite.center_y -= self.shake_offset[1]

        arcade.draw_text(f"Level {self.level}", 10, SCREEN_HEIGHT - 30,
                         arcade.color.WHITE, 16, font_name="Arial", bold=True)
        arcade.draw_text(f"Points {self.score}", 10, SCREEN_HEIGHT - 60,
                         arcade.color.WHITE, 16, font_name="Arial", bold=True)
        arcade.draw_text(f"Lives {self.lives}", SCREEN_WIDTH - 120, SCREEN_HEIGHT - 30,
                         arcade.color.WHITE, 16, font_name="Arial", bold=True)

        if not self.game_started and not self.game_over and not self.level_complete:
            arcade.draw_text(self.start_message, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50,
                             arcade.color.WHITE, 28, anchor_x="center", font_name="Arial", bold=True)
            arcade.draw_text("Controls: arrows Left/Right", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                             arcade.color.WHITE, 20, anchor_x="center", font_name="Arial")

        if self.game_over:
            arcade.draw_text("GAME OVER", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                             arcade.color.RED, 48, anchor_x="center", font_name="Arial", bold=True)
            arcade.draw_text("Tap R for restart", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60,
                             arcade.color.WHITE, 24, anchor_x="center", font_name="Arial", bold=True)
        elif self.level_complete:
            arcade.draw_text("Level complete!", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                             arcade.color.GOLD, 48, anchor_x="center", font_name="Arial", bold=True)
            arcade.draw_text("Tap SPACE to continue", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60,
                             arcade.color.WHITE, 24, anchor_x="center", font_name="Arial", bold=True)

    def on_key_press(self, key, modifiers):
        if key == arcade.key.LEFT:
            self.paddle.change_x = -PADDLE_SPEED
            if not self.game_started and not self.game_over and not self.level_complete:
                self.start_game()
        elif key == arcade.key.RIGHT:
            self.paddle.change_x = PADDLE_SPEED
            if not self.game_started and not self.game_over and not self.level_complete:
                self.start_game()
        elif key == arcade.key.R and self.game_over:
            self.restart_game()
        elif key == arcade.key.SPACE and self.level_complete:
            self.next_level()

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.LEFT, arcade.key.RIGHT):
            self.paddle.change_x = 0

    def start_game(self):
        if not self.game_started:
            self.game_started = True
            ball = self.ball_list[0]
            ball.active = True
            ball.change_x = random.choice([-1, 1]) * self.current_ball_speed
            ball.change_y = self.current_ball_speed
            self.start_message = ""

    def update_paddle(self, delta_time):
        self.paddle.center_x += self.paddle.change_x * delta_time
        if self.paddle.left < 0:
            self.paddle.left = 0
        if self.paddle.right > SCREEN_WIDTH:
            self.paddle.right = SCREEN_WIDTH

    def update_ball(self, delta_time):
        ball = self.ball_list[0]

        if not ball.active:
            ball.center_x = self.paddle.center_x
            return

        ball.center_x += ball.change_x * delta_time
        ball.center_y += ball.change_y * delta_time

        if ball.left < 0:
            ball.left = 0
            ball.change_x *= -1
            self.sound_hit.play(volume=0.3)
        elif ball.right > SCREEN_WIDTH:
            ball.right = SCREEN_WIDTH
            ball.change_x *= -1
            self.sound_hit.play(volume=0.3)
        if ball.top > SCREEN_HEIGHT:
            ball.top = SCREEN_HEIGHT
            ball.change_y *= -1
            self.sound_hit.play(volume=0.3)

        if ball.bottom < 0:
            self.lives -= 1
            self.shake_time = 8
            self.sound_lose.play(volume=0.5)

            if self.lives <= 0:
                self.game_over = True
            else:
                ball.center_x = self.paddle.center_x
                ball.center_y = 100
                ball.change_x = 0
                ball.change_y = 0
                ball.active = False
                self.game_started = False
                self.start_message = "Move the platform to continue!"

        if arcade.check_for_collision(ball, self.paddle):
            if ball.change_y < 0:
                ball.bottom = self.paddle.top

            hit_pos = (ball.center_x - self.paddle.center_x) / (PADDLE_WIDTH / 2)
            angle = hit_pos * (math.pi / 4)
            speed = math.sqrt(ball.change_x ** 2 + ball.change_y ** 2)
            speed = max(speed, self.current_ball_speed * 0.8)

            ball.change_x = math.sin(angle) * speed
            ball.change_y = abs(math.cos(angle)) * speed

            self.sound_hit.play(volume=0.3)

        hit_list = arcade.check_for_collision_with_list(ball, self.brick_list)

        if hit_list:
            brick = hit_list[0]

            dx = ball.center_x - brick.center_x
            dy = ball.center_y - brick.center_y

            if abs(dx) > abs(dy):
                if dx > 0:
                    ball.left = brick.right
                else:
                    ball.right = brick.left
                ball.change_x *= -1
            else:
                if dy > 0:
                    ball.bottom = brick.top
                else:
                    ball.top = brick.bottom
                ball.change_y *= -1

            brick.hits += 1

            if brick.original_color == arcade.color.GRAY and brick.hits == 1:
                brick.color = arcade.color.GRAY

            if brick.hits >= brick.hits_required:
                if brick in self.brick_list:
                    self.brick_list.remove(brick)
                if brick in self.all_sprites:
                    self.all_sprites.remove(brick)

                if brick.original_color == arcade.color.WHITE:
                    self.score += self.level * 10
                else:
                    self.score += self.level * 20

                self.sound_brick.play(volume=0.4)
            else:
                self.sound_hit.play(volume=0.3)

    def on_update(self, delta_time):
        if self.game_over or self.level_complete:
            return

        self.update_paddle(delta_time)
        self.update_ball(delta_time)

        if len(self.brick_list) == 0:
            self.level_complete = True
            self.sound_win.play(volume=0.5)

    def next_level(self):
        self.level += 1
        if self.level > 2:
            arcade.draw_text("WIN!", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                             arcade.color.GOLD, 64, anchor_x="center", font_name="Arial", bold=True)
            arcade.draw_text(f"Final score: {self.score}", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 70,
                             arcade.color.WHITE, 32, anchor_x="center", font_name="Arial", bold=True)
            self.game_over = True
            return
        self.setup_level(self.level)
        self.level_complete = False
        self.game_started = False
        self.start_message = "Move the platform for next level!"

    def restart_game(self):
        self.level = 1
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.level_complete = False
        self.game_started = False
        self.start_message = "Move the platform to start!"
        self.setup_level(1)


def main():
    window = MyGame()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()