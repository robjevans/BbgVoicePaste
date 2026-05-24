import time

import pyautogui
import pyperclip

from config import CLIPBOARD_RESTORE_DELAY_SECONDS, RESTORE_CLIPBOARD


def paste_text(
    text: str,
    restore_clipboard: bool = RESTORE_CLIPBOARD,
    restore_delay_seconds: float = CLIPBOARD_RESTORE_DELAY_SECONDS,
    logger=None,
) -> None:
    """Paste text into the currently focused field without pressing Enter."""
    previous_clipboard = _safe_get_clipboard(logger)

    try:
        pyperclip.copy(text)
    except Exception as exc:
        raise RuntimeError(f"Could not copy dictated text to clipboard: {exc}") from exc

    try:
        pyautogui.hotkey("ctrl", "v")
    except Exception as exc:
        raise RuntimeError(f"Could not send Ctrl+V: {exc}") from exc

    if restore_clipboard and previous_clipboard is not None:
        time.sleep(restore_delay_seconds)
        _safe_set_clipboard(previous_clipboard, logger)


def _safe_get_clipboard(logger=None) -> str | None:
    try:
        return pyperclip.paste()
    except Exception as exc:
        message = f"Clipboard warning: could not read existing clipboard: {exc}"
        if logger:
            logger.warning(message)
        else:
            print(message)
        return None


def _safe_set_clipboard(value: str, logger=None) -> None:
    try:
        pyperclip.copy(value)
    except Exception as exc:
        message = f"Clipboard warning: could not restore clipboard: {exc}"
        if logger:
            logger.warning(message)
        else:
            print(message)
