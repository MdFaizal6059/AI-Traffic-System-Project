"""Run the TN Traffic AI Gradio app."""

import os

from app.ui import build_app


if __name__ == "__main__":
    port = int(os.getenv("PORT", "7860"))
    host = os.getenv("GRADIO_SERVER_NAME", "0.0.0.0")
    build_app().queue().launch(server_name=host, server_port=port, show_error=True)

