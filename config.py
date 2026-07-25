from pydantic_settings import BaseSettings
class Ustawienia(BaseSettings):
    openrouter_api_key: str
    model_config = {'env_file': ".env"}

