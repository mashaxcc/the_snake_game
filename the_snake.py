"""Игра «Изгиб Питона» — классическая «Змейка» на Pygame."""
from random import randint

import pygame

# Размеры окна и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Клавиши управления:
MOVEMENT_KEYS = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}

# Цвета:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
POISON_COLOR = (0, 0, 255)
SNAKE_COLOR = (0, 255, 0)

# Скорость игры и усложнение:
SPEED = 10
SPEED_STEP = 2
APPLES_PER_LEVEL = 5

# Игровое окно и часы:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(self, body_color=None):
        """Задаёт позицию в центре экрана и цвет объекта."""
        self.position = SCREEN_CENTER
        self.body_color = body_color

    def draw(self):
        """Отрисовывает объект; переопределяется в дочерних классах."""

    def draw_cell(self, position):
        """Отрисовывает одну ячейку с рамкой."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко; с другим цветом используется и как отрава."""

    def __init__(self, body_color=APPLE_COLOR, occupied_cells=()):
        """Задаёт цвет и случайную начальную позицию."""
        super().__init__(body_color)
        self.randomize_position(occupied_cells)

    def randomize_position(self, occupied_cells=()):
        """Перемещает объект в случайную свободную ячейку."""
        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied_cells:
                break

    def draw(self):
        """Отрисовывает объект на игровом поле."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка, которой управляет игрок."""

    def __init__(self, body_color=SNAKE_COLOR):
        """Создаёт змейку в начальном состоянии."""
        super().__init__(body_color)
        self.reset()

    def reset(self):
        """Возвращает змейку в начальное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применяет направление, выбранное игроком."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def get_head_position(self):
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def move(self):
        """Сдвигает змейку на одну ячейку с переходом через край."""
        head_x, head_y = self.get_head_position()
        shift_x, shift_y = self.direction
        self.positions.insert(0, (
            (head_x + shift_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + shift_y * GRID_SIZE) % SCREEN_HEIGHT,
        ))
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self):
        """Затирает след и отрисовывает змейку."""
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)
        for position in self.positions:
            self.draw_cell(position)


def handle_keys(game_object):
    """Обрабатывает закрытие окна и нажатия клавиш."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN and event.key in MOVEMENT_KEYS:
            new_direction = MOVEMENT_KEYS[event.key]
            opposite = (-new_direction[0], -new_direction[1])
            if opposite != game_object.direction:
                game_object.next_direction = new_direction


def main():
    """Запускает основной игровой цикл."""
    pygame.init()
    screen.fill(BOARD_BACKGROUND_COLOR)
    snake = Snake()
    apple = Apple(occupied_cells=snake.positions)
    poisons = []

    while True:
        # Каждые пять яблок добавляют одну отраву и ускоряют игру.
        clock.tick(SPEED + SPEED_STEP * len(poisons))
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()
        poison_cells = [poison.position for poison in poisons]

        if head in snake.positions[1:] or head in poison_cells:
            snake.reset()
            poisons.clear()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)
        elif head == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions + poison_cells)
            if (snake.length - 1) % APPLES_PER_LEVEL == 0:
                occupied_cells = [
                    *snake.positions, *poison_cells, apple.position
                ]
                poisons.append(Apple(POISON_COLOR, occupied_cells))

        for game_object in (snake, apple, *poisons):
            game_object.draw()
        pygame.display.set_caption(f'Змейка | Счёт: {snake.length - 1}')
        pygame.display.update()


if __name__ == '__main__':
    main()
