from pydantic import BaseModel
from typing import List, Optional

class MetadataItem(BaseModel):
    category: str  # e.g., "Location", "Device", "Author"
    tag: str       # e.g., "GPSLatitude", "Model"
    value: str
    description: Optional[str] = None
    risk_level: str # HIGH, MEDIUM, LOW

class AnalysisResponse(BaseModel):
    filename: str
    file_type: str
    size_bytes: number
    metadata: List[MetadataItem]

class ScrubOptions(BaseModel):
    remove_gps: bool = True
    remove_exif: bool = True
    remove_xmp: bool = True  # Adobe/Author metadata
    remove_interop: bool = True # Device interoperability
