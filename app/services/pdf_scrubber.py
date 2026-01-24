import io
import pikepdf
from app.models.schemas import MetadataItem

def extract_pdf_metadata(file_content: bytes) -> list[MetadataItem]:
    metadata = []
    try:
        # Open PDF from bytes
        pdf = pikepdf.Pdf.open(io.BytesIO(file_content))
        doc_info = pdf.docinfo
        
        # Standard keys: /Author, /Creator, /Producer, /CreationDate, /ModDate
        for key, value in doc_info.items():
            # key is like '/Author'
            clean_key = key.strip("/")
            
            risk = "LOW"
            if clean_key in ["Author", "Creator"]: risk = "HIGH"
            if clean_key in ["Producer", "Keywords"]: risk = "MEDIUM"
            if "Date" in clean_key: risk = "MEDIUM"
            
            metadata.append(MetadataItem(
                category="PDF Info",
                tag=clean_key,
                value=str(value),
                risk_level=risk
            ))
            
        # Check XMP if needed (pikepdf handles XMP separately)
        try:
            if pdf.xmp is not None:
                metadata.append(MetadataItem(
                    category="XMP",
                    tag="XMP Metadata",
                    value="Present",
                    risk_level="MEDIUM"
                ))
        except (AttributeError, Exception):
            pass
            
    except Exception as e:
        pass

    return metadata

def scrub_pdf(file_content: bytes) -> bytes:
    """
    Removes PDF metadata and XMP.
    """
    try:
        # Open
        pdf = pikepdf.Pdf.open(io.BytesIO(file_content))
        
        # Remove standard docinfo
        # We delete all keys
        keys = list(pdf.docinfo.keys())
        for key in keys:
            del pdf.docinfo[key]
            
        # Remove XMP
        try:
            pdf.xmp = None
        except (AttributeError, Exception):
            pass

        # Save to memory
        output = io.BytesIO()
        pdf.save(output)
        return output.getvalue()

    except Exception as e:
        raise ValueError(f"Failed to scrub PDF: {e}")
