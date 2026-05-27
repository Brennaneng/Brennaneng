from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str
    github_token: str = ""
    tavily_api_key: str = ""
    model: str = "claude-opus-4-7"
    projects_dir: str = "./projects"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
