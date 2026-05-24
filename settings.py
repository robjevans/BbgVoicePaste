import json
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from app_paths import resource_path, user_config_dir
from config import (
    CHANNELS,
    CLIPBOARD_RESTORE_DELAY_SECONDS,
    HOTKEY,
    MAX_RECORDING_SECONDS,
    MIN_RECORDING_SECONDS,
    PRELOAD_TRANSCRIBER,
    RESTORE_CLIPBOARD,
    SAMPLE_RATE,
    TEMP_WAV_PREFIX,
    TRANSCRIPTION_ENGINE,
    WHISPER_INITIAL_PROMPT,
    WHISPER_LANGUAGE,
    WHISPER_MODEL,
)


CONFIG_FILE_NAME = "config.json"
EXAMPLE_CONFIG_FILE_NAME = "config.example.json"


@dataclass
class AppSettings:
    hotkey: str = HOTKEY
    sample_rate: int = SAMPLE_RATE
    channels: int = CHANNELS
    restore_clipboard: bool = RESTORE_CLIPBOARD
    clipboard_restore_delay_seconds: float = CLIPBOARD_RESTORE_DELAY_SECONDS
    min_recording_seconds: float = MIN_RECORDING_SECONDS
    max_recording_seconds: int = MAX_RECORDING_SECONDS
    temp_wav_prefix: str = TEMP_WAV_PREFIX
    transcription_engine: str = TRANSCRIPTION_ENGINE
    whisper_model: str = WHISPER_MODEL
    whisper_language: str = WHISPER_LANGUAGE
    whisper_initial_prompt: str = WHISPER_INITIAL_PROMPT
    preload_transcriber: bool = PRELOAD_TRANSCRIBER

    @classmethod
    def from_dict(cls, values: dict[str, Any]) -> "AppSettings":
        defaults = asdict(cls())
        merged = defaults | {key: value for key, value in values.items() if key in defaults}
        return cls(**merged)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def user_config_path() -> Path:
    return user_config_dir() / CONFIG_FILE_NAME


def example_config_path() -> Path:
    return resource_path(EXAMPLE_CONFIG_FILE_NAME)


def ensure_user_config() -> Path:
    config_dir = user_config_dir()
    config_dir.mkdir(parents=True, exist_ok=True)
    path = user_config_path()
    if not path.exists():
        example = example_config_path()
        if example.exists():
            shutil.copyfile(example, path)
        else:
            write_settings(path, AppSettings())
    return path


def load_settings() -> AppSettings:
    path = ensure_user_config()
    try:
        with path.open("r", encoding="utf-8") as file:
            values = json.load(file)
    except (OSError, json.JSONDecodeError):
        return AppSettings()

    if not isinstance(values, dict):
        return AppSettings()
    return AppSettings.from_dict(values)


def write_settings(path: Path, settings: AppSettings) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(settings.to_dict(), file, indent=2)
        file.write("\n")
