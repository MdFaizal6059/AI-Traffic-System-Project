"""Main entry point for Hugging Face Spaces native Gradio deployment."""

import os
import sys

# Force Python to search the local directory first for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app.ui import build_app

# Define 'demo' globally so Hugging Face's SDK launcher can find and host it
demo = build_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "7860"))
    # Bind to 0.0.0.0 to accept external traffic in the Hugging Face environment
    demo.queue().launch(
        server_name="0.0.0.0", 
        server_port=port, 
        show_error=True
    )
