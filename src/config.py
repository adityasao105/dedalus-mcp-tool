# config.py

import os
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

# Server config
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8080"))

# Firebase configuration
FIREBASE_CREDENTIALS_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH")
FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID")

# (Optional) If you want to support Base64‑encoded credentials instead of a file path:
FIREBASE_CREDENTIALS_BASE64 = os.getenv("FIREBASE_CREDENTIALS_BASE64")

# Dedalus / MCP config (if needed)
DEDALUS_API_KEY = os.getenv("DEDALUS_API_KEY")
MCP_SERVER_SLUG = os.getenv("MCP_SERVER_SLUG")

# Other custom defaults / tool‑specific config
QUERY_DEFAULT_LIMIT = int(os.getenv("QUERY_DEFAULT_LIMIT", "10"))
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Media / survey tool specific configuration
MEDIA_COLLECTION_NAME = os.getenv("MEDIA_COLLECTION_NAME", "media")
SURVEY_MIN_MEMORIES_DEFAULT = int(os.getenv("SURVEY_MIN_MEMORIES_DEFAULT", "3"))
SURVEY_QUESTION_COUNT = int(os.getenv("SURVEY_QUESTION_COUNT", "5"))
