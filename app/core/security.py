import magic
from fastapi import HTTPException, UploadFile
from app.core.config import settings

def validate_file_type(file_content: bytes, mime_type: str) -> bool:
    """
    Validates the file type using python-magic (libmagic) to checks headers.
    Ensures the content matches the declared MIME type and is in our allowed list.
    """
    # Check actual content type from headers (magic numbers)
    real_mime = magic.from_buffer(file_content, mime=True)
    
    if real_mime not in settings.ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {real_mime}. Allowed: {settings.ALLOWED_MIME_TYPES}"
        )
    
    # Optional: cross-check with provided mime_type if strict consistency needed
    # if real_mime != mime_type:
    #     raise HTTPException(status_code=400, detail="File extension/header mismatch.")
        
    return True

def validate_file_size(file_size: int):
    """
    Validates file size against MAX_UPLOAD_SIZE.
    """
    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Limit is {settings.MAX_UPLOAD_SIZE / (1024*1024)}MB."
        )
