"""Правила «Клеточной арены»."""

from dataclasses import dataclass
from math import hypot, sqrt
from random import Random


WIDTH = 880
HEIGHT = 500
FOOD_COUNT = 105
FOOD_MASS = 3
WIN_MASS = 300
EAT_RATIO = 1.25

Point = tuple[float, float]


@dataclass
class Cell:
    """Игровая клетка с координатами центра, массой и цветом."""

    x: float
    y: float
    mass: int
    color: str

    @property
    def radius(self) -> float:
        """Вернуть радиус в пикселях."""
        return 2.8 * sqrt(self.mass)

    @property
    def position(self) -> Point:
        """Вернуть координаты центра."""
        return self.x, self.y

    def keep_inside(self) -> None:
        """Оставить всю клетку в пределах поля."""
        radius = self.radius
        self.x = min(WIDTH - radius, max(radius, self.x))
        self.y = min(HEIGHT - radius, max(radius, self.y))

    def move(self, target: Point, dt: float) -> None:
        """Сдвинуть клетку по направлению к цели за dt секунд."""
        dx = target[0] - self.x
        dy = target[1] - self.y
        distance = hypot(dx, dy)
        if distance == 0:
            return

        speed = 250 / (1 + self.radius / 36)
        step = min(distance, speed * dt)
        self.x += dx / distance * step
        self.y += dy / distance * step
        self.keep_inside()

    def can_eat(self, other: "Cell") -> bool:
        """Проверить соотношение масс для поглощения."""
        return self.mass >= other.mass * EAT_RATIO

    def distance_to(self, point: Point) -> float:
        """Вычислить расстояние от центра до точки."""
        return hypot(self.x - point[0], self.y - point[1])


class Arena:
    """Хранит живые клетки, корм и результат раунда."""

    def __init__(self, rng: Random | None = None) -> None:
        """Создать арену с начальным набором клеток."""
        self.rng = rng if rng is not None else Random()
        self.player = Cell(WIDTH / 2, HEIGHT / 2, 36, "#56ddbd")
        self.bots = [
            Cell(110, 110, 17, "#b8abff"),
            Cell(770, 110, 26, "#79b6ff"),
            Cell(115, 390, 52, "#f4799c"),
            Cell(765, 385, 69, "#ffaf76"),
            Cell(440, 434, 20, "#c8dd7d"),
        ]
        self.food: list[Point] = []
        self.result: str | None = None
        self._refill_food()

    def advance(self, target: Point, dt: float) -> None:
        """Выполнить один шаг движения и обработать поглощения."""
        if self.result is not None:
            return

        cells = [self.player, *self.bots]
        # Цели всех ботов вычисляются по состоянию в начале кадра.
        bot_targets = [self._bot_target(bot, cells) for bot in self.bots]
        for cell, destination in zip(cells, [target, *bot_targets]):
            cell.move(destination, dt)

        self._collect_food(cells)
        if self._eat_cells(cells):
            self.result = "lost"
        elif self.player.mass >= WIN_MASS:
            self.result = "won"
        self._refill_food()

    def _bot_target(self, bot: Cell, cells: list[Cell]) -> Point:
        neighbors = [cell for cell in cells if cell is not bot]
        threats = [
            cell for cell in neighbors
            if cell.can_eat(bot) and bot.distance_to(cell.position) < 120
        ]
        if threats:
            threat = min(threats, key=lambda cell: bot.distance_to(cell.position))
            return 2 * bot.x - threat.x, 2 * bot.y - threat.y

        prey = [
            cell for cell in neighbors
            if bot.can_eat(cell) and bot.distance_to(cell.position) < 135
        ]
        if prey:
            nearest = min(prey, key=lambda cell: bot.distance_to(cell.position))
            return nearest.position

        return min(self.food, key=bot.distance_to, default=bot.position)

    def _collect_food(self, cells: list[Cell]) -> None:
        available = []
        for point in self.food:
            for cell in cells:
                if cell.distance_to(point) <= cell.radius:
                    cell.mass += FOOD_MASS
                    cell.keep_inside()
                    break
            else:
                available.append(point)
        self.food = available

    def _eat_cells(self, cells: list[Cell]) -> bool:
        eaten = set()
        largest_first = sorted(cells, key=lambda cell: cell.mass, reverse=True)
        for hunter in largest_first:
            if id(hunter) in eaten:
                continue
            for prey in largest_first:
                if hunter is prey or id(prey) in eaten:
                    continue
                # Центр добычи должен зайти достаточно глубоко внутрь.
                overlap = hunter.radius - 0.35 * prey.radius
                distance = hunter.distance_to(prey.position)
                if hunter.can_eat(prey) and distance <= overlap:
                    hunter.mass += prey.mass
                    hunter.keep_inside()
                    eaten.add(id(prey))
        self.bots = [bot for bot in self.bots if id(bot) not in eaten]
        return id(self.player) in eaten

    def _refill_food(self) -> None:
        while len(self.food) < FOOD_COUNT:
            self.food.append((
                self.rng.uniform(8, WIDTH - 8),
                self.rng.uniform(8, HEIGHT - 8),
            ))

