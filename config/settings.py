
import os
from pathlib import Path

BASE_URL: str = "https://api.kinopoisk.dev"
DEFAULT_TIMEOUT: int = 10


def _load_env() -> None:
    """Подхватывает переменные из файла .env в корне проекта.

    Явно заданные переменные окружения имеют приоритет: os.environ.setdefault
    не перезаписывает существующие значения.
    """
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"'))


_load_env()

TOKEN: str = os.getenv("KP_TOKEN", "")
