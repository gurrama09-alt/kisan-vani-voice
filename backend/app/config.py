import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "sample_prices.json"


class Settings:
    """Application settings loaded from environment variables with safe empty defaults."""

    @property
    def data_gov_api_key(self) -> str:
        return os.getenv("DATA_GOV_API_KEY", "").strip()

    @property
    def llm_api_key(self) -> str:
        return os.getenv("LLM_API_KEY", "").strip()

    @property
    def llm_base_url(self) -> str:
        return os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")

    @property
    def llm_model(self) -> str:
        return os.getenv("LLM_MODEL", "gpt-4o-mini").strip()

    @property
    def twilio_account_sid(self) -> str:
        return os.getenv("TWILIO_ACCOUNT_SID", "").strip()

    @property
    def twilio_auth_token(self) -> str:
        return os.getenv("TWILIO_AUTH_TOKEN", "").strip()

    @property
    def twilio_phone_number(self) -> str:
        return os.getenv("TWILIO_PHONE_NUMBER", "").strip()

    @property
    def db_path(self) -> str:
        default_path = str(BASE_DIR / "storage" / "kisanvani.db")
        return os.getenv("DB_PATH", default_path).strip() or default_path

    @property
    def has_data_api(self) -> bool:
        return bool(self.data_gov_api_key)

    @property
    def has_llm(self) -> bool:
        return bool(self.llm_api_key)

    @property
    def has_twilio(self) -> bool:
        return bool(self.twilio_account_sid and self.twilio_auth_token)


settings = Settings()
