from PIL import Image, ExifTags
import piexif
import io
from app.models.schemas import MetadataItem

def _get_exif_tag_label(key):
    return ExifTags.TAGS.get(key, key)

def extract_image_metadata(file_content: bytes) -> list[MetadataItem]:
    metadata = []
    try:
        # Load image from bytes
        image = Image.open(io.BytesIO(file_content))
        
        # 1. Basic EXIF
        exif_data = image.getexif()
        if exif_data:
            for tag_id, value in exif_data.items():
                tag_name = _get_exif_tag_label(tag_id)
                # Filter out binary data or very long strings
                if isinstance(value, bytes) and len(value) > 100:
                    value = "<Binary Data>"
                
                risk = "LOW"
                if "GPS" in str(tag_name): risk = "HIGH"
                if "Make" in str(tag_name) or "Model" in str(tag_name): risk = "MEDIUM"
                
                metadata.append(MetadataItem(
                    category="EXIF",
                    tag=str(tag_name),
                    value=str(value),
                    risk_level=risk
                ))

        # 2. GPS specific (often stored in a separate IFD)
        # Note: Pillow's getexif() might not recursively get GPS. 
        # For deeper GPS, we might need piexif or granular dict lookup if getexif doesn't suffice.
        # But commonly getexif() covers the standard tags. 
        # We can also check image.info.get('exif') with piexif for more detail.
        
        if 'exif' in image.info:
            try:
                exif_dict = piexif.load(image.info['exif'])
                # GPS is key 'GPS' -> 34853 in standard, or piexif.GPSIFD
                if piexif.GPSIFD in exif_dict:
                    gps = exif_dict[piexif.GPSIFD]
                    if gps:
                        metadata.append(MetadataItem(
                            category="Location",
                            tag="GPS Data Found",
                            value="Present",
                            risk_level="HIGH"
                        ))
            except Exception:
                pass 
                
    except Exception as e:
        # Not an image or corrupt
        print(f"Error reading image: {e}")
        pass

    return metadata

def scrub_image(file_content: bytes, mime_type: str) -> bytes:
    """
    Removes metadata by creating a new image content without the EXIF block.
    """
    try:
        original = Image.open(io.BytesIO(file_content))
        
        # Strip metadata by saving to a new buffer without 'exif' kwarg
        # We copy data to a new image to ensure we drop all app segments
        data = list(original.getdata())
        clean_image = Image.new(original.mode, original.size)
        clean_image.putdata(data)
        
        # Retain original format (JPEG/PNG)
        # If JPEG, we MUST specify format, otherwise it defaults to PNG or errors
        fmt = original.format if original.format else "JPEG"
        
        output = io.BytesIO()
        clean_image.save(output, format=fmt, quality=95) # High quality preservation
        return output.getvalue()
        
    except Exception as e:
        raise ValueError(f"Failed to scrub image: {e}")
