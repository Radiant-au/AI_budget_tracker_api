from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock
from unicodedata import normalize

import av
from faster_whisper import WhisperModel

from app.config import Settings


class TranscriptionError(Exception):
    status_code = 422


class UnsupportedAudioTypeError(TranscriptionError):
    status_code = 415


class AudioTooLargeError(TranscriptionError):
    status_code = 413


class AudioTooLongError(TranscriptionError):
    status_code = 413


class TranscriptionUnavailableError(TranscriptionError):
    status_code = 503


@dataclass(frozen=True)
class TranscriptionResult:
    text: str
    language: str
    duration_seconds: float


class TranscriptionService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        try:
            self._settings.transcription_model_cache_dir.mkdir(parents=True, exist_ok=True)
            self._model = WhisperModel(
                settings.transcription_model,
                device=settings.transcription_device,
                compute_type=settings.transcription_compute_type,
                download_root=str(settings.transcription_model_cache_dir),
            )
        except Exception as error:
            raise TranscriptionUnavailableError(
                "Unable to initialize the configured speech transcription model"
            ) from error
        self._model_lock = Lock()

    @property
    def max_upload_bytes(self) -> int:
        return self._settings.transcription_max_upload_bytes

    def transcribe(
        self,
        audio_bytes: bytes,
        filename: str | None,
        content_type: str | None,
    ) -> TranscriptionResult:
        normalized_content_type = (content_type or "").split(";", maxsplit=1)[0].lower()
        if normalized_content_type not in self._settings.transcription_allowed_mime_types:
            raise UnsupportedAudioTypeError(
                f"Unsupported audio type: {normalized_content_type or 'missing'}"
            )
        if not audio_bytes:
            raise TranscriptionError("Audio upload must not be empty")
        if len(audio_bytes) > self._settings.transcription_max_upload_bytes:
            raise AudioTooLargeError("Audio upload exceeds the configured size limit")

        suffix = Path(filename or "audio").suffix or ".audio"
        temp_path: Path | None = None
        try:
            with NamedTemporaryFile(suffix=suffix, delete=False) as temporary_file:
                temporary_file.write(audio_bytes)
                temp_path = Path(temporary_file.name)

            duration_seconds = self._read_duration(temp_path)
            if duration_seconds > self._settings.transcription_max_duration_seconds:
                raise AudioTooLongError("Audio exceeds the configured duration limit")

            transcript, language = self._transcribe_file(temp_path)
            return TranscriptionResult(
                text=transcript,
                language=language,
                duration_seconds=duration_seconds,
            )
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

    def _read_duration(self, audio_path: Path) -> float:
        try:
            with av.open(str(audio_path)) as container:
                if container.duration is not None:
                    return float(container.duration / av.time_base)
                for stream in container.streams.audio:
                    if stream.duration is not None and stream.time_base is not None:
                        return float(stream.duration * stream.time_base)
        except av.FFmpegError as error:
            raise TranscriptionError("Unable to decode the uploaded audio") from error
        raise TranscriptionError("Unable to determine the uploaded audio duration")

    def _transcribe_file(self, audio_path: Path) -> tuple[str, str]:
        try:
            options: dict[str, object] = {
                "language": self._settings.transcription_language,
                "task": "transcribe",
                "vad_filter": True,
            }
            if self._settings.transcription_initial_prompt:
                options["initial_prompt"] = self._settings.transcription_initial_prompt
            with self._model_lock:
                segments, info = self._model.transcribe(str(audio_path), **options)
                text = normalize("NFC", " ".join(segment.text.strip() for segment in segments)).strip()
        except Exception as error:
            raise TranscriptionUnavailableError("Speech transcription failed") from error

        if not text:
            raise TranscriptionError("No speech was detected in the uploaded audio")
        return text, info.language or self._settings.transcription_language
