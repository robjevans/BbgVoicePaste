import argparse
import threading
import time
import traceback
from pathlib import Path

import keyboard

from logging_setup import configure_logging
from paste_helper import paste_text
from recorder import Recorder
from settings import AppSettings, ensure_user_config, load_settings
from text_cleaner import format_raw_transcript
from transcriber import Transcriber, TranscriptionError
from tray_app import TrayApp


class BloombergVoicePasteApp:
    def __init__(self, settings: AppSettings, logger, console: bool = False) -> None:
        self.settings = settings
        self.logger = logger
        self.console = console
        self.recorder = Recorder(
            sample_rate=settings.sample_rate,
            channels=settings.channels,
            min_recording_seconds=settings.min_recording_seconds,
            max_recording_seconds=settings.max_recording_seconds,
            temp_wav_prefix=settings.temp_wav_prefix,
            logger=logger,
        )
        self.transcriber = Transcriber(
            engine=settings.transcription_engine,
            whisper_model=settings.whisper_model,
            language=settings.whisper_language,
            initial_prompt=settings.whisper_initial_prompt,
            logger=logger,
        )
        self._lock = threading.Lock()
        self._recording = False
        self._processing = False
        self._status = "Idle"
        self._press_handler = None
        self._release_handler = None

    def start(self) -> None:
        self._press_handler = keyboard.on_press_key(
            self.settings.hotkey,
            lambda event: self.start_recording(),
            suppress=True,
        )
        self._release_handler = keyboard.on_release_key(
            self.settings.hotkey,
            lambda event: self.stop_recording(),
            suppress=True,
        )
        self.logger.info("App started; hotkey=%s model=%s", self.settings.hotkey, self.settings.whisper_model)
        self._console(f"Bloomberg Voice Paste running. Hold {self.settings.hotkey} to record.")

        if self.settings.preload_transcriber:
            threading.Thread(target=self.transcriber.warm_up, daemon=True).start()

    def shutdown(self) -> None:
        self.logger.info("App stopping")
        for handler in (self._press_handler, self._release_handler):
            if handler is not None:
                try:
                    keyboard.unhook(handler)
                except Exception:
                    self.logger.exception("Failed to unhook keyboard handler")

        if self.recorder.is_recording:
            try:
                wav_path = self.recorder.stop()
                if wav_path is not None:
                    wav_path.unlink(missing_ok=True)
            except Exception:
                self.logger.exception("Failed to stop active recording during shutdown")

        self._set_status("Idle")
        self._console("Bloomberg Voice Paste stopped.")

    def status(self) -> str:
        with self._lock:
            return self._status

    def start_recording(self) -> None:
        with self._lock:
            if self._recording or self._processing:
                return
            self._recording = True
            self._status = "Recording"

        try:
            self.recorder.start()
            self.logger.info("Recording started")
            self._console("Recording...")
        except Exception as exc:
            with self._lock:
                self._recording = False
                self._status = "Error"
            self.logger.exception("Recording start failed")
            self._console(f"Recording error: {exc}")

    def stop_recording(self) -> None:
        with self._lock:
            if not self._recording:
                return
            self._recording = False
            self._processing = True
            self._status = "Processing"

        started_at = time.monotonic()
        try:
            wav_path = self.recorder.stop()
            self.logger.info("Recording stopped; duration_seconds=%.2f", time.monotonic() - started_at)
        except Exception as exc:
            with self._lock:
                self._processing = False
                self._status = "Error"
            self.logger.exception("Recording stop failed")
            self._console(f"Recording stop error: {exc}")
            return

        threading.Thread(target=self._process_recording, args=(wav_path,), daemon=True).start()

    def _process_recording(self, wav_path: Path | None) -> None:
        try:
            if wav_path is None:
                self.logger.info("Recording ignored because it was too short or empty")
                self._console("Recording too short or empty; nothing pasted.")
                return

            self._console("Processing...")
            transcribe_started_at = time.monotonic()
            raw_text = self.transcriber.transcribe(wav_path)
            self.logger.info("Transcription completed; duration_seconds=%.2f", time.monotonic() - transcribe_started_at)
            if not raw_text:
                self.logger.info("Transcription returned empty text")
                self._console("Transcription returned empty text; nothing pasted.")
                return

            paste_ready_text = format_raw_transcript(raw_text)
            if not paste_ready_text:
                self.logger.info("Formatted transcript was empty")
                self._console("Formatted transcript is empty; nothing pasted.")
                return

            paste_text(
                paste_ready_text,
                restore_clipboard=self.settings.restore_clipboard,
                restore_delay_seconds=self.settings.clipboard_restore_delay_seconds,
                logger=self.logger,
            )
            self.logger.info("Paste completed")
            self._console("Pasted.")
        except TranscriptionError as exc:
            self._set_status("Error")
            self.logger.error("Transcription error: %s", exc)
            self._console(f"Transcription error: {exc}")
        except Exception:
            self._set_status("Error")
            self.logger.exception("Unexpected processing error")
            if self.console:
                traceback.print_exc()
        finally:
            if wav_path is not None:
                try:
                    wav_path.unlink(missing_ok=True)
                except Exception:
                    self.logger.exception("Could not delete temporary audio file")
            with self._lock:
                self._processing = False
                if self._status != "Error":
                    self._status = "Idle"

    def _set_status(self, status: str) -> None:
        with self._lock:
            self._status = status

    def _console(self, message: str) -> None:
        if self.console:
            print(message)


def main() -> None:
    parser = argparse.ArgumentParser(description="Bloomberg Voice Paste")
    parser.add_argument("--console", action="store_true", help="Run with console status output instead of tray mode.")
    args = parser.parse_args()

    ensure_user_config()
    settings = load_settings()
    logger = configure_logging()
    app = BloombergVoicePasteApp(settings, logger, console=args.console)
    app.start()

    if args.console:
        print(f"Hold {settings.hotkey} to record. Release {settings.hotkey} to paste. Press Ctrl+C to quit.")
        try:
            keyboard.wait()
        except KeyboardInterrupt:
            pass
        finally:
            app.shutdown()
        return

    tray = TrayApp(app.status, app.shutdown, logger)
    try:
        tray.run()
    except Exception:
        logger.exception("Tray app failed")
        app.shutdown()
        raise


if __name__ == "__main__":
    main()
