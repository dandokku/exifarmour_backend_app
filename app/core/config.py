from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "ExifArmor API"
    API_V1_STR: str = "/api/v1"
    
    # 25 MB Limit to prevent RAM exhaustion
    MAX_UPLOAD_SIZE: int = 25 * 1024 * 1024 
    
    ALLOWED_MIME_TYPES: set[str] = {
        "image/jpeg",
        "image/png",
        "application/pdf"
    }

settings = Settings()
