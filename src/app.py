"""Окно, ввод и таймер «Клеточной арены»."""

import tkinter as tk
from time import perf_counter

from .model import HEIGHT, WIDTH, WIN_MASS, Arena, Point
from .renderer import ArenaRenderer


class GameApp:
    """Связывает ввод пользователя, модель и отрисовку."""

    def __init__(self) -> None:
        """Создать окно и показать стартовый экран."""
        self.root = tk.Tk()
        self.root.title("Клеточная арена")
        self.root.configure(bg="#101a29")
        self.root.resizable(False, False)
        self.arena = Arena()
        self.target: Point | None = None
        self.state = "ready"
        self.last_frame = perf_counter()

        header = tk.Frame(self.root, bg="#101a29", padx=16, pady=10)
        header.pack(fill="x")
        tk.Label(
            header, text="Клеточная арена", bg="#101a29",
            fg="#f3f8ff", font=("Segoe UI", 18, "bold"),
        ).pack(side="left")
        self.stats = tk.Label(
            header, bg="#101a29", fg="#9ee6d7", font=("Segoe UI", 12),
        )
        self.stats.pack(side="right")

        self.canvas = tk.Canvas(
            self.root, width=WIDTH, height=HEIGHT, bg="#182639",
            highlightthickness=0,
        )
        self.canvas.pack()
        self.renderer = ArenaRenderer(self.canvas)

        footer = tk.Frame(self.root, bg="#101a29", padx=12, pady=8)
        footer.pack(fill="x")
        self.play_button = tk.Button(footer, width=13, command=self.toggle_play)
        self.play_button.pack(side="left", padx=(0, 6))
        tk.Button(footer, text="Заново", width=10, command=self.restart).pack(
            side="left"
        )
        tk.Label(
            footer, text="Мышь — движение    Пробел — пауза    R — заново",
            bg="#101a29", fg="#c6d6e8", font=("Segoe UI", 10),
        ).pack(side="right")

        self.canvas.bind("<Motion>", self._on_pointer)
        self.canvas.bind("<Leave>", self._on_leave)
        self.root.bind("<space>", lambda event: self.toggle_play())
        self.root.bind("<KeyPress>", self._on_key)
        self._draw()

    def run(self) -> None:
        """Запустить таймер и цикл событий Tkinter."""
        self.root.after(16, self._tick)
        self.root.mainloop()

    def toggle_play(self) -> str:
        """Начать, приостановить или продолжить игру."""
        if self.arena.result is not None:
            self.restart()
        else:
            self.state = "paused" if self.state == "playing" else "playing"
            self.last_frame = perf_counter()
            self.root.focus_set()
            self._draw()
        return "break"

    def restart(self) -> str:
        """Начать новый раунд без создания второго таймера."""
        self.arena = Arena()
        self.target = None
        self.state = "playing"
        self.last_frame = perf_counter()
        self.root.focus_set()
        self._draw()
        return "break"

    def _on_key(self, event: tk.Event) -> str | None:
        windows_r = (
            self.root.tk.call("tk", "windowingsystem") == "win32"
            and event.keycode == 82
        )
        if event.keysym.lower() == "r" or windows_r:
            return self.restart()
        return None

    def _on_pointer(self, event: tk.Event) -> None:
        self.target = event.x, event.y

    def _on_leave(self, event: tk.Event) -> None:
        self.target = None

    def _tick(self) -> None:
        now = perf_counter()
        dt = min(now - self.last_frame, 0.05)
        self.last_frame = now
        if self.state == "playing" and self.arena.result is None:
            target = (
                self.target if self.target is not None
                else self.arena.player.position
            )
            self.arena.advance(target, dt)
            self._draw()
        self.root.after(16, self._tick)

    def _draw(self) -> None:
        overlay = None
        button_text = "Пауза"
        if self.arena.result == "won":
            overlay = "Победа", "Масса достигла цели. Нажмите R для нового раунда."
            button_text = "Играть снова"
        elif self.arena.result == "lost":
            overlay = "Раунд окончен", "Вас поглотила другая клетка. Нажмите R."
            button_text = "Играть снова"
        elif self.state == "ready":
            overlay = "Войти на арену", "Собирайте корм и вырастите до массы 300."
            button_text = "Играть"
        elif self.state == "paused":
            overlay = "Пауза", "Нажмите пробел, чтобы продолжить."
            button_text = "Продолжить"

        self.stats.configure(text=f"Масса   {self.arena.player.mass} / {WIN_MASS}")
        self.play_button.configure(text=button_text)
        self.renderer.draw(self.arena, overlay)

