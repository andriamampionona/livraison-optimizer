from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres123:@localhost:5432/livraison_db"
    SECRET_KEY: str = "-p844TcvE8nM1FYOBsKDBg59SEMcYK5SAnR5nmnwRAJuPrlhdwSb0QkmtEUgdADL29my7xUfx0JVCpoordLxDw"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
