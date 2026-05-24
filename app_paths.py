import os
import sys
from pathlib import Path


APP_NAME = "BloombergVoicePaste"


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def app_base_dir() -> Path:
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def resource_base_dir() -> Path:
    frozen_resource_dir = getattr(sys, "_MEIPASS", None)
    if frozen_resource_dir:
        return Path(frozen_resource_dir).resolve()
    return app_base_dir()


def resource_path(*parts: str) -> Path:
    return resource_base_dir().joinpath(*parts)


def user_config_dir() -> Path:
    base = os.environ.get("BVP_CONFIG_DIR") or os.environ.get("APPDATA")
    if base:
        return Path(base) / APP_NAME
    return Path.home() / "AppData" / "Roaming" / APP_NAME


def user_log_dir() -> Path:
    base = os.environ.get("BVP_LOG_DIR") or os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base) / APP_NAME / "logs"
    return Path.home() / "AppData" / "Local" / APP_NAME / "logs"


def bundled_ffmpeg_bin_dir() -> Path:
    return resource_path("ffmpeg", "bin")


def bundled_model_path(model_name: str) -> Path:
    return resource_path("models", f"{model_name}.pt")


def bundled_torch_lib_dir() -> Path:
    return resource_path("torch", "lib")
