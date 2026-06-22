from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    meta_app_id: str = Field("", env="META_APP_ID")
    meta_app_secret: str = Field("", env="META_APP_SECRET")
    meta_access_token: str = Field("", env="META_ACCESS_TOKEN")
    meta_api_version: str = Field("v21.0", env="META_API_VERSION")
    meta_redirect_uri: str = Field("http://localhost:8000/auth/callback", env="META_REDIRECT_URI")

    # Claude / Anthropic
    anthropic_api_key: str = Field("", env="ANTHROPIC_API_KEY")

    # TikTok
    tiktok_client_key: str = Field("", env="TIKTOK_CLIENT_KEY")
    tiktok_client_secret: str = Field("", env="TIKTOK_CLIENT_SECRET")
    tiktok_access_token: str = Field("", env="TIKTOK_ACCESS_TOKEN")

    # YouTube / Google
    youtube_client_id: str = Field("", env="YOUTUBE_CLIENT_ID")
    youtube_client_secret: str = Field("", env="YOUTUBE_CLIENT_SECRET")
    youtube_refresh_token: str = Field("", env="YOUTUBE_REFRESH_TOKEN")

    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(8000, env="PORT")
    debug: bool = Field(False, env="DEBUG")

    model_config = {"env_file": ".env", "case_sensitive": False}


settings = Settings()
