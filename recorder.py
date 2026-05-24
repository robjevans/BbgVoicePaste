import tempfile
import time
import wave
from pathlib import Path

import numpy as np
import sounddevice as sd

from config import CHANNELS, MAX_RECORDING_SECONDS, MIN_RECORDING_SECONDS, SAMPLE_RATE, TEMP_WAV_PREFIX


class Recorder:
    def __init__(
        self,
        sample_rate: int = SAMPLE_RATE,
        channels: int = CHANNELS,
        min_recording_seconds: float = MIN_RECORDING_SECONDS,
        max_recording_seconds: int = MAX_RECORDING_SECONDS,
        temp_wav_prefix: str = TEMP_WAV_PREFIX,
        logger=None,
    ) -> None:
        self.sample_rate = sample_rate
        self.channels = channels
        self.min_recording_seconds = min_recording_seconds
        self.max_recording_seconds = max_recording_seconds
        self.temp_wav_prefix = temp_wav_prefix
        self.logger = logger
        self._frames: list[np.ndarray] = []
        self._stream: sd.InputStream | None = None
        self._started_at: float | None = None
        self._sample_count = 0
        self._max_samples = int(self.max_recording_seconds * self.sample_rate)

    @property
    def is_recording(self) -> bool:
        return self._stream is not None

    def start(self) -> None:
        if self.is_recording:
            return

        self._frames = []
        self._started_at = time.monotonic()
        self._sample_count = 0
        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype="int16",
            callback=self._audio_callback,
        )
        self._stream.start()

    def stop(self) -> Path | None:
        if not self.is_recording:
            return None

        assert self._stream is not None
        self._stream.stop()
        self._stream.close()
        self._stream = None

        duration = time.monotonic() - (self._started_at or time.monotonic())
        self._started_at = None
        if duration < self.min_recording_seconds or not self._frames:
            return None

        audio = np.concatenate(self._frames, axis=0)
        if len(audio) > self._max_samples:
            audio = audio[: self._max_samples]

        wav_path = Path(tempfile.gettempdir()) / f"{self.temp_wav_prefix}{int(time.time() * 1000)}.wav"
        with wave.open(str(wav_path), "wb") as wav_file:
            wav_file.setnchannels(self.channels)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(audio.tobytes())

        return wav_path

    def _audio_callback(self, indata, frames, time_info, status) -> None:
        if status:
            message = f"Audio warning: {status}"
            if self.logger:
                self.logger.warning(message)
            else:
                print(message)
        remaining = self._max_samples - self._sample_count
        if remaining <= 0:
            return

        chunk = indata[:remaining].copy()
        self._frames.append(chunk)
        self._sample_count += len(chunk)
