from pathlib import Path
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode


class Settings(BaseSettings):
    supabase_url: str
    supabase_key: str
    dashscope_api_key: str
    dashscope_base_url: str = "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
    qwen_text_model: str = "qwen3-max"
    cors_origin: str = "*"
    transcription_model: str = "medium"
    transcription_device: str = "cpu"
    transcription_compute_type: str = "int8"
    transcription_language: str = "my"
    transcription_model_cache_dir: Path = Path(".cache/faster-whisper")
    transcription_allowed_mime_types: Annotated[tuple[str, ...], NoDecode] = (
        "audio/webm",
        "audio/wav",
        "audio/mpeg",
        "audio/mp4",
    )
    transcription_max_upload_bytes: int = Field(default=10 * 1024 * 1024, gt=0)
    transcription_max_duration_seconds: float = Field(default=120, gt=0)
    transcription_initial_prompt: str | None = "ကျပ် လစာ အစားအသောက် သွားလာရေး"

    @field_validator("transcription_allowed_mime_types", mode="before")
    @classmethod
    def parse_transcription_allowed_mime_types(cls, value: object) -> tuple[str, ...]:
        if isinstance(value, str):
            return tuple(
                mime_type.strip().lower()
                for mime_type in value.split(",")
                if mime_type.strip()
            )
        if isinstance(value, (list, tuple)):
            return tuple(str(mime_type).strip().lower() for mime_type in value)
        raise ValueError("transcription_allowed_mime_types must be a comma-separated list")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
