from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    event_api_url: str = ""
    event_api_key: SecretStr = SecretStr("")
    frontend_origin: str = "http://localhost:5173"
    data_dir: Path = BACKEND_DIR / "data"
    trust_proxy: bool = False
    rate_limit_per_minute: int = 20
    global_rate_limit_per_minute: int = 200
    upstream_timeout_s: float = 10.0
    embed_batch_size: int = 16

    top_k: int = 30
    min_profile_candidates: int = 10
    min_group_size: int = 2
    max_narrowing: int = 3
    stale_year: int = 2020
