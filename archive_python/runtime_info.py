"""Runtime reporting."""

from __future__ import annotations

import os
import platform
import sys

from app.config import ALLOWED_MODELS


def version_report() -> dict[str, str]:
    runtime = "kaggle" if os.getenv("KAGGLE_KERNEL_RUN_TYPE") else "local"
    if "google.colab" in sys.modules:
        runtime = "colab"
    return {
        "runtime": runtime,
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "allowed_models": ", ".join(ALLOWED_MODELS),
        "mission": "Tamil Nadu Smart Mobility Mission 2035",
    }
