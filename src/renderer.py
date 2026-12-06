"""Отрисовка поля на Tkinter Canvas."""

from tkinter import Canvas

from .model import HEIGHT, WIDTH, Arena, Cell


class ArenaRenderer:
    """Рисует один кадр по текущему состоянию арены."""

    def __init__(self, canvas: Canvas) -> None:
        """Нарисовать неподвижную сетку."""
        self.canvas = canvas
        for x in range(40, WIDTH, 40):
            canvas.create_line(x, 0, x, HEIGHT, fill="#223246")
        for y in range(40, HEIGHT, 40):
            canvas.create_line(0, y, WIDTH, y, fill="#223246")

    def draw(self, arena: Arena, overlay: tuple[str, str] | None) -> None:
        """Обновить корм, клетки и центральное сообщение."""
        self.canvas.delete("frame")
        food_colors = ("#81aafd", "#aa97dd", "#7fba99")
        for x, y in arena.food:
            self.canvas.create_oval(
                x - 3, y - 3, x + 3, y + 3,
                fill=food_colors[int(x) % len(food_colors)],
                outline="", tags="frame",
            )

        cells = sorted([*arena.bots, arena.player], key=lambda cell: cell.mass)
        for cell in cells:
            if cell is arena.player:
                outline = "#ecfff9"
            elif cell.can_eat(arena.player):
                outline = "#ffb36b"
            elif arena.player.can_eat(cell):
                outline = "#c8d6e5"
            else:
                outline = cell.color
            self._draw_cell(cell, outline, cell is arena.player)

        if overlay:
            self._draw_overlay(*overlay)

    def _draw_cell(self, cell: Cell, outline: str, is_player: bool) -> None:
        radius = cell.radius
        x, y = cell.position
        self.canvas.create_oval(
            x - radius, y - radius, x + radius, y + radius,
            fill=cell.color, outline=outline, width=2, tags="frame",
        )
        label = f"Вы · {cell.mass}" if is_player else str(cell.mass)
        self.canvas.create_text(
            x, y, text=label, fill="#101c29",
            font=("Segoe UI", 9, "bold"), tags="frame",
        )

    def _draw_overlay(self, title: str, subtitle: str) -> None:
        x, y = WIDTH // 2, HEIGHT // 2
        self.canvas.create_rectangle(
            x - 250, y - 66, x + 250, y + 66,
            fill="#142237", outline="#526e89", width=2, tags="frame",
        )
        self.canvas.create_text(
            x, y - 18, text=title, fill="#f3f8ff",
            font=("Segoe UI", 24, "bold"), tags="frame",
        )
        self.canvas.create_text(
            x, y + 26, text=subtitle, fill="#c6d6e8",
            font=("Segoe UI", 11), tags="frame",
        )

