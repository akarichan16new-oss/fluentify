import os
from dotenv import load_dotenv


# Load variables from backend/.env during local development
load_dotenv()


class Config:
    """
    Main configuration for the Flask backend.
    Values come from environment variables where possible.
    """

    # Flask secret key
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-this")

    # Frontend URL for CORS
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

    # Optional production frontend URL
    PRODUCTION_FRONTEND_URL = os.getenv("PRODUCTION_FRONTEND_URL", "")

    # Text input limit
    MAX_TEXT_LENGTH = int(os.getenv("MAX_TEXT_LENGTH", 12000))

    # OpenAI / AI provider settings
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5.5")

    # Flask environment
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"

    # Server port
    PORT = int(os.getenv("PORT", 5000))

    # Basic safety settings
    JSON_SORT_KEYS = False