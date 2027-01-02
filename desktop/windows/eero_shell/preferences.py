"""What the shell remembers between launches: window size and position, the zoom level and the notification choice."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

FILE_NAME = "window.json"
MIN_SIZE = (480, 600)


@dataclass
class Preferences:
    """Sizes are in logical pixels, the unit ``webview.create_window`` takes; None means "not chosen yet"."""

    width: int | None = None
    height: int | None = None
    x: int | None = None
    y: int | None = None
    maximized: bool = False
    zoom: float = 1.0
    notify: bool = False  # "Notify on Status Changes": off until the user turns it on

    @classmethod
    def load(cls, folder: Path) -> "Preferences":
        try:
            loaded = cls(**json.loads((folder / FILE_NAME).read_text(encoding="utf-8")))
            loaded.zoom = min(max(float(loaded.zoom), 0.25), 5.0)
            return loaded
        except (OSError, ValueError, TypeError):
            return cls()

    def save(self, folder: Path) -> None:
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / FILE_NAME).write_text(json.dumps(asdict(self)), encoding="utf-8")
        except OSError:
            pass  # only a convenience: the next launch uses the default size

    def window_arguments(self, screens: list[tuple[int, int, int, int]]) -> dict:
        """
        Size and position for ``create_window``, given each screen as (x, y, width, height); the first is the main one.

        A saved position is used only while its title bar is still on a screen.
        """
        if not self.width or not self.height:
            width, height = default_size(*screens[0][2:]) if screens else (1280, 850)
            return {"width": width, "height": height}
        arguments = {
            "width": max(self.width, MIN_SIZE[0]), "height": max(self.height, MIN_SIZE[1]), "maximized": self.maximized}
        if self.x is not None and self.y is not None:
            middle, title_bar = self.x + self.width // 2, self.y + 15
            if any(x <= middle < x + w and y <= title_bar < y + h for x, y, w, h in screens):
                arguments.update(x=self.x, y=self.y)
        return arguments


def default_size(screen_width: int, screen_height: int) -> tuple[int, int]:
    """Same proportions as the macOS app."""
    width = min(max(int(screen_width * 0.8), 900), min(1600, screen_width))
    height = min(max(int(screen_height * 0.85), 600), screen_height)
    return width, height
