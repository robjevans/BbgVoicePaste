import json
import os
import tempfile
from pathlib import Path

from settings import AppSettings, ensure_user_config, load_settings, user_config_path, write_settings
from startup import startup_command


def test_first_run_config_creation():
    with tempfile.TemporaryDirectory() as temp_dir:
        previous = os.environ.get("BVP_CONFIG_DIR")
        os.environ["BVP_CONFIG_DIR"] = temp_dir
        try:
            path = ensure_user_config()
            assert path.exists()
            assert path == Path(temp_dir) / "BloombergVoicePaste" / "config.json"
        finally:
            _restore_env("BVP_CONFIG_DIR", previous)


def test_malformed_config_falls_back_to_defaults():
    with tempfile.TemporaryDirectory() as temp_dir:
        previous = os.environ.get("BVP_CONFIG_DIR")
        os.environ["BVP_CONFIG_DIR"] = temp_dir
        try:
            ensure_user_config()
            user_config_path().write_text("{bad json", encoding="utf-8")
            settings = load_settings()
            assert settings.hotkey == AppSettings().hotkey
        finally:
            _restore_env("BVP_CONFIG_DIR", previous)


def test_config_overrides_defaults():
    with tempfile.TemporaryDirectory() as temp_dir:
        previous = os.environ.get("BVP_CONFIG_DIR")
        os.environ["BVP_CONFIG_DIR"] = temp_dir
        try:
            ensure_user_config()
            user_config_path().write_text(json.dumps({"hotkey": "F8", "whisper_model": "small"}), encoding="utf-8")
            settings = load_settings()
            assert settings.hotkey == "F8"
            assert settings.whisper_model == "small"
            assert settings.sample_rate == AppSettings().sample_rate
        finally:
            _restore_env("BVP_CONFIG_DIR", previous)


def test_write_settings_round_trip():
    with tempfile.TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "config.json"
        expected = AppSettings(hotkey="F9", whisper_model="base")
        write_settings(path, expected)
        values = json.loads(path.read_text(encoding="utf-8"))
        assert values["hotkey"] == "F9"
        assert values["whisper_model"] == "base"


def test_startup_command_quotes_executable_path():
    command = startup_command(Path(r"C:\Program Files\BloombergVoicePaste\BloombergVoicePaste.exe"))
    assert command == r'"C:\Program Files\BloombergVoicePaste\BloombergVoicePaste.exe"'


def _restore_env(name: str, previous: str | None) -> None:
    if previous is None:
        os.environ.pop(name, None)
    else:
        os.environ[name] = previous


if __name__ == "__main__":
    test_first_run_config_creation()
    test_malformed_config_falls_back_to_defaults()
    test_config_overrides_defaults()
    test_write_settings_round_trip()
    test_startup_command_quotes_executable_path()
    print("settings tests passed")
