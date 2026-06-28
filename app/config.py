from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    telegram_bot_token: str
    telegram_chat_id: str
    github_webhook_secret: str
    allowed_repos: str = ""
    port: int = 8000

    @property
    def allowed_repo_set(self) -> set[str]:
        if not self.allowed_repos.strip():
            return set()
        return {repo.strip() for repo in self.allowed_repos.split(",") if repo.strip()}


settings = Settings()
