"""Provider-neutral placeholder for a future optional AI connection.

The core application does not call external services. A future provider can be
selected here and read credentials from environment variables or Streamlit secrets.
"""
class AIService:
    def __init__(self, provider=None):
        self.provider = provider

    def available(self):
        return False  # No provider selected; no API key or network call is required.
