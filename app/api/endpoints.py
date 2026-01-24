from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from app.models.schemas import AnalysisResponse, MetadataItem
from app.core.config import settings
from app.core.security import validate_file_type, validate_file_size
from app.services.image_scrubber import extract_image_metadata, scrub_image
from app.services.pdf_scrubber import extract_pdf_metadata, scrub_pdf
import io

router = APIRouter()

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_file(file: UploadFile = File(...)):
    """
    Receives a file, validatest it, and returns extracted metadata.
    No file is saved to disk.
    """
    contents = await file.read()
    validate_file_size(len(contents))
    validate_file_type(contents, file.content_type)
    
    metadata = []
    if file.content_type == "application/pdf":
        metadata = extract_pdf_metadata(contents)
    elif file.content_type in ["image/jpeg", "image/png"]:
        metadata = extract_image_metadata(contents)
    else:
        # Fallback or error already caught by validate_file_type
        pass
        
    return AnalysisResponse(
        filename=file.filename,
        file_type=file.content_type,
        size_bytes=len(contents),
        metadata=metadata
    )

@router.post("/scrub")
async def scrub_file(file: UploadFile = File(...)):
    """
    Receives a file, scrubs metadata in-memory, and returns the Clean file.
    """
    contents = await file.read()
    validate_file_size(len(contents))
    validate_file_type(contents, file.content_type)
    
    clean_data = b""
    
    try:
        if file.content_type == "application/pdf":
            clean_data = scrub_pdf(contents)
        elif file.content_type in ["image/jpeg", "image/png"]:
            clean_data = scrub_image(contents, file.content_type)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type for scrubbing")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")
        
    # Create generator for streaming response
    def iterfile():
        yield clean_data
        
    # Determine filename prefix
    clean_filename = f"scrubbed_{file.filename}"
    
    return StreamingResponse(
        io.BytesIO(clean_data),
        media_type=file.content_type,
        headers={"Content-Disposition": f"attachment; filename={clean_filename}"}
    )
