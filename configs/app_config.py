from dotenv import load_dotenv
import os
import redis

load_dotenv()

class APPCONFIG:
    # Session configuration
    SESSION_PERMANENT  = False
    SESSION_USE_SIGNER = True
    SESSION_COOKIE_SAMESITE = "lax"
    SESSION_COOKIE_SECURE = False
    SESSION_TYPE = "redis"
    SESSION_REDIS = redis.from_url(os.environ.get("REDIS_URL"))
    SECRET_KEY = os.environ.get("SECRET_KEY")

    # Google OAuth configuration
    GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET")
    BASE_URL = os.environ.get("BASE_URL", "http://localhost:5000")
    API_PREFIX = os.environ.get("API_PREFIX", "")
    GOOGLE_REDIRECT_PATH = os.environ.get("GOOGLE_REDIRECT_PATH", "/auth/google/callback")

    @property
    def GOOGLE_REDIRECT_URI(self):
        return f"{self.BASE_URL}{self.API_PREFIX}{self.GOOGLE_REDIRECT_PATH}"
