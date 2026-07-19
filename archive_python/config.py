"""Secret-safe configuration for TN Traffic AI."""

from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass


ALLOWED_MODELS = ("gemini-2.5-flash", "gemini-2.5-pro")
DEFAULT_MODEL = "gemini-2.5-flash"


def load_notebook_secret() -> None:
    """Load a Gemini key from local, Kaggle, or Colab secrets when available."""

    if os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
        return
    try:
        from kaggle_secrets import UserSecretsClient

        client = UserSecretsClient()
        for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            value = client.get_secret(name)
            if value:
                os.environ["GEMINI_API_KEY"] = value
                return
    except Exception:
        pass
    try:
        from google.colab import userdata

        for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            value = userdata.get(name)
            if value:
                os.environ["GEMINI_API_KEY"] = value
                return
    except Exception:
        pass


@dataclass(frozen=True)
class Settings:
    app_name: str = "TN Traffic AI"
    model_name: str = DEFAULT_MODEL
    external_actions_enabled: bool = False
    region: str = "Tamil Nadu"
    mission: str = "Tamil Nadu Smart Mobility Mission 2035"
    custom_api_key: str | None = None

    @property
    def api_key(self) -> str | None:
        if self.custom_api_key:
            return self.custom_api_key
        return os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

    def validate_model(self) -> str:
        if self.model_name not in ALLOWED_MODELS:
            raise ValueError(f"Blocked model '{self.model_name}'. Allowed models: {ALLOWED_MODELS}")
        return self.model_name

    def secret_status(self) -> dict[str, str]:
        return {
            "present": str(bool(self.api_key)),
            "message": "Gemini key found" if self.api_key else "No key found; deterministic traffic AI simulation mode",
        }


def get_settings(model_name: str = DEFAULT_MODEL, custom_api_key: str | None = None) -> Settings:
    load_notebook_secret()
    settings = Settings(model_name=model_name, custom_api_key=custom_api_key)
    settings.validate_model()
    return settings
