# игра змейка
import random

import pygame

GRID_SIZE = 20       # размер одной клетки
SCREEN_WIDTH = 640   # ширина окна (32 клетки по 20 пикселей)
SCREEN_HEIGHT = 480  # высота окна (24 клетки)

# сколько клеток вмещается по ширине и высоте
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# цвета
BOARD_BACKGROUND_COLOR = (0, 0, 0)    # цвет поля (черный)
APPLE_COLOR = (255, 0, 0)             # цвет яблока
SNAKE_BODY_COLOR = (0, 255, 0)        # цвет змейки
SNAKE_HEAD_COLOR = (0, 100, 0)        # цвет рамки клетки

# направления движения
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# словарь: (клавиша, текущее направление) -> новое направление
# противоположных разворотов в нем нет, поэтому повернуться назад нельзя
KEYBOARD_CONTROLS = {
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_UP, LEFT): UP,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_RIGHT, UP): RIGHT,
    (pygame.K_RIGHT, DOWN): RIGHT,
}

# создаем окно и часы прямо здесь, на уровне модуля
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс"""

    def __init__(self, position=None, body_color=None):
        # если позицию не передали, ставим объект в центр окна
        self.position = position or (
            SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
        )
        self.body_color = body_color

    def draw(self):
        """Отрисовка объекта, переопределяется в классах ниже."""


class Apple(GameObject):
    """Круглое яблоко для змейки"""

    def __init__(self, snake_positions=None, body_color=APPLE_COLOR):
        super().__init__(body_color=body_color)
        self.randomize_position(snake_positions)

    def randomize_position(self, snake_positions=None):
        """Яблоко появляется в случайном месте"""
        while True:
            new_position = (
                random.randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            # проверяем чтобы яблоко не появилось на змейке
            if new_position not in (snake_positions or []):
                self.position = new_position
                break

    def draw(self):
        """Круглое яблоко"""
        pos_x, pos_y = self.position
        # круг рисуется от центра, поэтому берем центр клетки
        center_x = pos_x + GRID_SIZE // 2
        center_y = pos_y + GRID_SIZE // 2
        radius = GRID_SIZE // 2
        pygame.draw.circle(
            screen, self.body_color, (center_x, center_y), radius
        )


class Snake(GameObject):
    """Класс змейки"""

    def __init__(self, body_color=SNAKE_BODY_COLOR, length=1):
        super().__init__(body_color=body_color)
        self.length = length
        # список клеток змейки, первая клетка это голова
        self.positions = [self.position]
        self.direction = RIGHT
        # сюда сохраняем куда повернуть на след шаге
        self.next_direction = None
        # клетка где был хвост (чтобы ее потом стереть)
        self.last = None

    def get_head_position(self):
        """Голова это первый элемент списка"""
        return self.positions[0]

    def update_direction(self, next_direction):
        """Меняем направление, но нельзя развернуться назад"""
        if next_direction:
            dx, dy = next_direction
            if (-dx, -dy) != self.direction:
                self.direction = next_direction

    def move(self):
        """Змейка ползет на одну клетку"""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        # % SCREEN_WIDTH и % SCREEN_HEIGHT чтобы змейка выезжала
        # на другую сторону поля
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )

        # голову в начало списка
        self.positions.insert(0, new_head)
        # если змейка выросла хвост не удаляем, иначе удаляем
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def reset(self):
        """Если змейка съела саму себя, то игра начинается заново"""
        self.length = 1
        self.positions = [
            (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        ]
        self.direction = random.choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def draw(self):
        """Все клеточки змейки"""
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))

            # заливаем клетку цветом змейки
            pygame.draw.rect(screen, self.body_color, rect)

            # рисуем рамку вокруг клетки
            pygame.draw.rect(screen, SNAKE_HEAD_COLOR, rect, 1)

        # стираем клетку где был хвост (закрашиваем цветом поля)
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)


def handle_keys(snake):
    """Управление змейкой"""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN:
            # смотрим в словаре, куда можно повернуть при текущем
            # направлении, если поворота нет — ничего не делаем
            snake.next_direction = KEYBOARD_CONTROLS.get(
                (event.key, snake.direction)
            )


def main():
    """Основной цикл игры"""
    snake = Snake()
    # занятые клетки передаем сразу, чтобы яблоко не появилось на змейке
    apple = Apple(snake.positions)

    while True:
        handle_keys(snake)
        snake.update_direction(snake.next_direction)
        snake.next_direction = None

        snake.move()

        # если голова на яблоке, то змейка его съела
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        # если врезалась сама в себя — начинаем заново
        # elif, потому что столкнуться с яблоком и собой одновременно нельзя
        elif snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        snake.draw()
        apple.draw()

        pygame.display.update()
        # скорость игры, 10 кадров в секунду
        clock.tick(10)


if __name__ == '__main__':
    main()
