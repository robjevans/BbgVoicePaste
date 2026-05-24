import os
import subprocess
import sys
from pathlib import Path
from typing import Callable

from app_paths import user_log_dir
from settings import user_config_path
from startup import is_startup_enabled, set_startup_enabled


class TrayApp:
    def __init__(
        self,
        get_status: Callable[[], str],
        quit_callback: Callable[[], None],
        logger,
    ) -> None:
        self.get_status = get_status
        self.quit_callback = quit_callback
        self.logger = logger
        self.icon = None

    def run(self) -> None:
        try:
            import pystray
            from PIL import Image, ImageDraw
        except ImportError as exc:
            raise RuntimeError("pystray and Pillow are required for tray mode. Run pip install -r requirements.txt.") from exc

        image = self._create_icon_image(Image, ImageDraw)
        menu = pystray.Menu(
            pystray.MenuItem(lambda item: f"Status: {self.get_status()}", None, enabled=False),
            pystray.MenuItem("Open Settings", self._open_settings),
            pystray.MenuItem("Open Logs", self._open_logs),
            pystray.MenuItem(
                "Start with Windows",
                self._toggle_startup,
                checked=lambda item: is_startup_enabled(),
            ),
            pystray.MenuItem("Quit", self._quit),
        )
        self.icon = pystray.Icon("BloombergVoicePaste", image, "Bloomberg Voice Paste", menu)
        self.icon.run()

    def stop(self) -> None:
        if self.icon is not None:
            self.icon.stop()

    def _quit(self, icon, item) -> None:
        self.quit_callback()
        self.stop()

    def _toggle_startup(self, icon, item) -> None:
        try:
            set_startup_enabled(not is_startup_enabled())
            if self.icon is not None:
                self.icon.update_menu()
        except Exception:
            self.logger.exception("Failed to toggle startup setting")

    def _open_settings(self, icon, item) -> None:
        self._open_path(user_config_path())

    def _open_logs(self, icon, item) -> None:
        user_log_dir().mkdir(parents=True, exist_ok=True)
        self._open_path(user_log_dir())

    def _open_path(self, path: Path) -> None:
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            else:
                subprocess.Popen(["open", str(path)])
        except Exception:
            self.logger.exception("Failed to open path: %s", path)

    def _create_icon_image(self, image_module, draw_module):
        image = image_module.new("RGBA", (64, 64), (16, 48, 96, 255))
        draw = draw_module.Draw(image)
        draw.rounded_rectangle((8, 8, 56, 56), radius=10, fill=(33, 96, 160, 255))
        draw.rectangle((29, 16, 35, 39), fill=(255, 255, 255, 255))
        draw.ellipse((24, 12, 40, 28), fill=(255, 255, 255, 255))
        draw.arc((20, 24, 44, 48), start=0, end=180, fill=(255, 255, 255, 255), width=4)
        draw.rectangle((30, 44, 34, 52), fill=(255, 255, 255, 255))
        return image
