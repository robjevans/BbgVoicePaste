from pathlib import Path
import os
import subprocess

from app_paths import bundled_ffmpeg_bin_dir, bundled_model_path, bundled_torch_lib_dir
from config import TRANSCRIPTION_ENGINE, WHISPER_INITIAL_PROMPT, WHISPER_LANGUAGE, WHISPER_MODEL


class TranscriptionError(RuntimeError):
    pass


class Transcriber:
    """Swappable transcription facade.

    Engine order:
    1. Local OpenAI Whisper package, if installed.
    2. SpeechRecognition, if installed. Its default recognizer uses Google's web API.

    Replace this class or pass a different engine later without changing main.py.
    """

    def __init__(
        self,
        engine: str = TRANSCRIPTION_ENGINE,
        whisper_model: str = WHISPER_MODEL,
        language: str = WHISPER_LANGUAGE,
        initial_prompt: str = WHISPER_INITIAL_PROMPT,
        logger=None,
    ) -> None:
        self.engine = engine
        self.whisper_model = whisper_model
        self.language = language
        self.initial_prompt = initial_prompt
        self.logger = logger
        self._whisper_model = None

    def transcribe(self, wav_path: str | Path) -> str:
        wav_path = str(wav_path)
        if self.engine in {"auto", "whisper"}:
            try:
                return self._transcribe_with_whisper(wav_path)
            except ImportError:
                if self.engine == "whisper":
                    raise TranscriptionError("Whisper is not installed. Install openai-whisper or use engine='auto'.")
            except FileNotFoundError as exc:
                message = "Whisper could not find ffmpeg. Install FFmpeg or use engine='speech_recognition'."
                if self.engine == "whisper":
                    raise TranscriptionError(message) from exc
                if self.logger:
                    self.logger.warning("%s Falling back to SpeechRecognition.", message)
                else:
                    print(f"Transcription warning: {message} Falling back to SpeechRecognition.")

        if self.engine in {"auto", "speech_recognition"}:
            try:
                return self._transcribe_with_speech_recognition(wav_path)
            except ImportError:
                if self.engine == "speech_recognition":
                    raise TranscriptionError("SpeechRecognition is not installed.")

        raise TranscriptionError(
            "No transcription engine is available. Install openai-whisper for local transcription "
            "or SpeechRecognition for the simple MVP fallback."
        )

    def warm_up(self) -> None:
        if self.engine not in {"auto", "whisper"}:
            return
        try:
            self._load_whisper_model()
        except ImportError:
            if self.engine == "whisper":
                raise
        except Exception as exc:
            if self.logger:
                self.logger.warning("Transcription warm-up warning: %s", exc)
            else:
                print(f"Transcription warm-up warning: {exc}")

    def _transcribe_with_whisper(self, wav_path: str) -> str:
        self._load_whisper_model()
        self._hide_whisper_ffmpeg_window()
        result = self._whisper_model.transcribe(
            wav_path,
            fp16=False,
            language=self.language,
            initial_prompt=self.initial_prompt,
        )
        return str(result.get("text", "")).strip()

    def _load_whisper_model(self) -> None:
        self._configure_torch_dll_path()
        import whisper

        if self._whisper_model is None:
            self._configure_ffmpeg_path()
            self._whisper_model = whisper.load_model(self._resolved_whisper_model())

    def _resolved_whisper_model(self) -> str:
        model_path = bundled_model_path(self.whisper_model)
        if model_path.exists():
            return str(model_path)
        return self.whisper_model

    def _configure_ffmpeg_path(self) -> None:
        ffmpeg_bin = bundled_ffmpeg_bin_dir()
        if ffmpeg_bin.exists():
            os.environ["PATH"] = f"{ffmpeg_bin}{os.pathsep}{os.environ.get('PATH', '')}"

    def _configure_torch_dll_path(self) -> None:
        torch_lib = bundled_torch_lib_dir()
        if not torch_lib.exists():
            return

        os.environ["PATH"] = f"{torch_lib}{os.pathsep}{os.environ.get('PATH', '')}"
        add_dll_directory = getattr(os, "add_dll_directory", None)
        if add_dll_directory is not None:
            add_dll_directory(str(torch_lib))

    def _hide_whisper_ffmpeg_window(self) -> None:
        if os.name != "nt":
            return

        import whisper.audio

        if getattr(whisper.audio.run, "_bvp_hidden_console", False):
            return

        original_run = whisper.audio.run

        def hidden_console_run(*args, **kwargs):
            kwargs.setdefault("creationflags", subprocess.CREATE_NO_WINDOW)
            return original_run(*args, **kwargs)

        hidden_console_run._bvp_hidden_console = True
        whisper.audio.run = hidden_console_run

    def _transcribe_with_speech_recognition(self, wav_path: str) -> str:
        import speech_recognition as sr

        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio = recognizer.record(source)

        try:
            return recognizer.recognize_google(audio).strip()
        except sr.UnknownValueError:
            return ""
        except sr.RequestError as exc:
            raise TranscriptionError(f"Speech recognition request failed: {exc}") from exc
